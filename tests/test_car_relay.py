"""The São Paulo relay: the app's queries pass, everything else is refused."""

from __future__ import annotations

import importlib.util
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import pytest
import requests

from camposcope.services import sicar

ROOT = Path(__file__).resolve().parents[1]
CODE = "MT-5108501-CBE0F5EDD27A4D7888E7392EA7D44793"
FEATURE = {"properties": {"cod_imovel": CODE, "uf": "MT", "municipio": "Vera", "area": 61.2},
           "geometry": {"type": "Polygon", "coordinates": [[[-55, -12], [-55, -12.1], [-55.1, -12], [-55, -12]]]}}


def _start(server):
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return f"http://127.0.0.1:{server.server_address[1]}"


@pytest.fixture()
def relay(monkeypatch):
    seen = []

    class Upstream(BaseHTTPRequestHandler):
        def do_GET(self):
            q = {k: v[0] for k, v in parse_qs(urlsplit(self.path).query).items()}
            seen.append((q, dict(self.headers)))
            hits = q.get("resultType") == "hits"
            body = b'<x numberMatched="7"/>' if hits else json.dumps({"features": [FEATURE]}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/xml" if hits else "application/json")
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *a):
            pass

    upstream = ThreadingHTTPServer(("127.0.0.1", 0), Upstream)
    spec = importlib.util.spec_from_file_location("car_relay", ROOT / "relay" / "main.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    monkeypatch.setattr(mod, "UPSTREAM", _start(upstream) + "/ows")
    server = mod.make_server(0)
    url = _start(server)
    monkeypatch.setattr(sicar, "SICAR_RELAY", url)
    monkeypatch.setattr(sicar, "_relay_token", ("test-token", float("inf")))
    sicar.clear_cache()
    yield url, seen
    sicar.clear_cache()
    server.shutdown()
    upstream.shutdown()


def test_every_query_the_app_makes_passes(relay):
    _, seen = relay
    record = sicar.by_code(CODE)
    assert record.municipio == "Vera"
    assert sicar.at_point(-12.05, -55.05, "MT")
    assert sicar.overlapping(record) == []
    assert sicar.count_in_municipio("MT", 5108501) == 7
    assert sicar.list_in_municipio("MT", 5108501)
    assert len(seen) == 5
    assert seen[0][0]["cql_filter"] == f"cod_imovel='{CODE}'"


def test_the_token_stays_at_the_relay(relay):
    _, seen = relay
    sicar.by_code(CODE)
    assert "Authorization" not in seen[0][1]


GOOD = {"service": "WFS", "request": "GetFeature", "typeName": "sicar:sicar_imoveis_mt", "cql_filter": "a=1"}


@pytest.mark.parametrize("change", [
    {"request": "GetCapabilities"}, {"service": "WMS"}, {"typeName": "other:layer"},
    {"cql_filter": ""}, {"url": "http://example.org"}, {"REQUEST": "GetMap"},
    {"typeNames": "other:layer", "typeName": "other:layer"},
])
def test_anything_else_is_refused(relay, change):
    url, seen = relay
    assert requests.get(url + "/ows", params={**GOOD, **change}, timeout=5).status_code == 400
    assert seen == []


def test_other_paths_and_methods_are_refused(relay):
    url, seen = relay
    assert requests.get(url + "/", params=GOOD, timeout=5).status_code == 404
    assert requests.post(url + "/ows", timeout=5).status_code == 501
    assert seen == []


def test_without_a_relay_the_app_calls_the_geoserver(monkeypatch):
    called = {}

    class R:
        status_code = 200

    class Session:
        def get(self, url, **kw):
            called.update(url=url, **kw)
            return R()

    monkeypatch.setattr(sicar, "SICAR_RELAY", "")
    monkeypatch.setattr(sicar, "get_session", lambda: Session())
    sicar._get({"request": "GetFeature"})
    assert called["url"] == sicar.SICAR_BASE and "headers" not in called
