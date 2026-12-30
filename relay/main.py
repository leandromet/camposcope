"""A small private relay between Camposcope and the CAR GeoServer.

Why: geoserver.car.gov.br answers only Brazilian addresses (checked 2026-12-30:
timeout from us-west1, HTTP 200 from southamerica-east1). The app stays where it
is; this service runs in São Paulo and passes on the few queries the app makes.

It is not an open proxy. The destination is fixed, only property queries that
carry a filter and 256-pixel map images are accepted, nothing is stored, and Cloud Run lets in only the
app's own service account (deploy it with --no-allow-unauthenticated).
Standard library only.
"""
import os
import re
import ssl
import sys
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qsl, urlencode, urlsplit

UPSTREAM = os.environ.get("UPSTREAM", "https://geoserver.car.gov.br/geoserver/sicar/ows")
TIMEOUT_S = 55
MAX_BYTES = 30_000_000
AGENT = "Camposcope-relay/1.0 (+https://github.com/leandromet/camposcope)"
WMS = os.environ.get("UPSTREAM_WMS", "https://geoserver.car.gov.br/geoserver/sicar/wms")
TILE = re.compile(r"^/tile/([a-z]{2})/(\d{1,2})/(\d{1,7})/(\d{1,7})\.png$")
MIN_ZOOM, MAX_ZOOM = 8, 22
HALF = 20037508.342789244          # half the width of the web map, in metres
LAYER = re.compile(r"^sicar:sicar_imoveis_[a-z]{2}$")
ALLOWED = {
    "service", "version", "request", "outputformat", "srsname", "typename", "typenames",
    "cql_filter", "maxfeatures", "count", "startindex", "sortby", "propertyname", "resulttype",
}


def context() -> ssl.SSLContext:
    """Certificate checks stay on; see services/sicar.py for the older ciphers."""
    c = ssl.create_default_context()
    c.maximum_version = ssl.TLSVersion.TLSv1_2
    c.set_ciphers("DEFAULT@SECLEVEL=1")
    return c


def refusal(params) -> str:
    """Why a query is not passed on, or '' when it is one the app makes."""
    names = [k.lower() for k, _ in params]
    p = {k.lower(): v for k, v in params}
    if len(names) != len(set(names)):
        return "repeated parameter"
    if set(names) - ALLOWED:
        return "parameter not allowed"
    if p.get("service", "").upper() != "WFS" or p.get("request", "").lower() != "getfeature":
        return "only WFS GetFeature"
    if not LAYER.match(p.get("typename") or p.get("typenames") or ""):
        return "only the CAR property layers"
    if not p.get("cql_filter", "").strip():
        return "a filter is required"
    return ""


def tile_query(path: str) -> str:
    """The WMS query for one map square, or '' when the path is not one.

    The relay builds the query itself, so a caller chooses only the state and
    the square: no other layer, size or style can be asked for.
    """
    m = TILE.match(path)
    if not m:
        return ""
    uf, z, x, y = m[1], int(m[2]), int(m[3]), int(m[4])
    if not (MIN_ZOOM <= z <= MAX_ZOOM and x < 2 ** z and y < 2 ** z):
        return ""
    side = 2 * HALF / 2 ** z
    west, north = -HALF + x * side, HALF - y * side
    return urlencode({
        "service": "WMS", "version": "1.1.1", "request": "GetMap",
        "layers": f"sicar:sicar_imoveis_{uf}", "styles": "", "format": "image/png",
        "transparent": "true", "cql_filter": "status_imovel NOT IN ('CA','RE')", "width": 256, "height": 256, "srs": "EPSG:3857",
        "bbox": f"{west},{north - side},{west + side},{north}"})


class Handler(BaseHTTPRequestHandler):
    server_version, sys_version = "relay", ""

    def reply(self, status, body, kind="text/plain; charset=utf-8"):
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        url = urlsplit(self.path)
        if url.path.startswith("/tile/"):
            query = tile_query(url.path)
            if not query or url.query:
                return self.reply(400, b"not a map square")
            return self.forward(f"{WMS}?{query}", 25)
        if url.path != "/ows":
            return self.reply(404, b"not found")
        params = parse_qsl(url.query, keep_blank_values=True)
        why = refusal(params)
        if why:
            return self.reply(400, why.encode())
        self.forward(f"{UPSTREAM}?{urlencode(params)}", TIMEOUT_S)

    def forward(self, target, timeout):
        req = urllib.request.Request(target, headers={"User-Agent": AGENT, "Accept": "*/*"})
        try:
            with urllib.request.urlopen(req, timeout=timeout, context=self.server.tls) as r:
                body, status, kind = r.read(MAX_BYTES + 1), r.status, r.headers.get("Content-Type")
        except urllib.error.HTTPError as e:
            body, status, kind = e.read(MAX_BYTES), e.code, e.headers.get("Content-Type")
        except OSError as e:                       # URLError, timeout, TLS
            print(f"upstream: {type(e).__name__}", file=sys.stderr, flush=True)
            return self.reply(504, b"the CAR server did not answer")
        if len(body) > MAX_BYTES:
            return self.reply(502, b"answer too large")
        self.reply(status, body, kind or "application/octet-stream")

    def log_message(self, *args):
        """No query is logged: it can carry a property code."""


def make_server(port: int) -> ThreadingHTTPServer:
    server = ThreadingHTTPServer(("0.0.0.0", port), Handler)
    server.daemon_threads = True
    server.tls = context() if UPSTREAM.startswith("https:") else None
    return server


if __name__ == "__main__":
    make_server(int(os.environ.get("PORT", "8080"))).serve_forever()
