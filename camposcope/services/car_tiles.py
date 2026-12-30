"""The CAR map images, passed on through the São Paulo relay.

The GeoServer answers only Brazilian addresses, so a visitor abroad cannot load
the CAR layer directly (doc/14-car-relay.md). When the relay is on, the browser
asks this app for the images instead.

It answers only for the squares the map really draws, inside Brazil. The number
of simultaneous requests is small on purpose: the GeoServer is a public service
(constraint C5). Images are kept in memory so nearby visitors reuse them.
"""

from __future__ import annotations

import asyncio
import logging
import threading
from collections import OrderedDict
from concurrent.futures import ThreadPoolExecutor
from typing import Dict, Mapping, Optional, Tuple

import requests

from ..config import sicar as vocab
from ..config.settings import BRAZIL_BBOX, SICAR_USER_AGENT
from . import sicar

logger = logging.getLogger(__name__)

Square = Tuple[str, int, int, int]                 # uf, z, x, y

MIN_ZOOM, MAX_ZOOM = 8, 22
MAX_CACHE_BYTES = 64_000_000
WORKERS = 5
#: Squares waiting or running. Beyond it the map shows a gap instead of a queue.
MAX_PENDING = 120
_HALF = 20037508.342789244
_PNG = b"\x89PNG\r\n\x1a\n"

_pool = ThreadPoolExecutor(max_workers=WORKERS, thread_name_prefix="car-map")
_running: Dict[Square, "asyncio.Future"] = {}
_cache: "OrderedDict[Square, bytes]" = OrderedDict()
_cache_bytes = 0
_lock = threading.Lock()
_local = threading.local()


def enabled() -> bool:
    return bool(sicar.SICAR_RELAY)


def _lonlat(x: float, y: float) -> Tuple[float, float]:
    import math

    return x / _HALF * 180, math.degrees(2 * math.atan(math.exp(y / _HALF * math.pi)) - math.pi / 2)


def parse(params: Mapping[str, str]) -> Optional[Square]:
    """The map square a Leaflet WMS query asks for, or None if it is not one."""
    p = {k.lower(): v for k, v in params.items()}
    layer = p.get("layers", "")
    uf = layer.rsplit("_", 1)[-1].upper()
    try:
        if vocab.layer_for_uf(uf) != layer or p.get("width") != "256" or p.get("height") != "256":
            return None
        west, south, east, north = (float(v) for v in p.get("bbox", "").split(","))
    except ValueError:
        return None
    side = east - west
    if not (0 < side <= 2 * _HALF) or abs((north - south) - side) > side * 1e-3:
        return None
    import math

    z = round(math.log2(2 * _HALF / side))
    if not MIN_ZOOM <= z <= MAX_ZOOM:
        return None
    exact = 2 * _HALF / 2 ** z
    fx, fy = (west + _HALF) / exact, (_HALF - north) / exact
    x, y = round(fx), round(fy)
    if abs(side - exact) > exact * 1e-3 or abs(fx - x) > 1e-2 or abs(fy - y) > 1e-2:
        return None
    lon0, lat0 = _lonlat(west, south)
    lon1, lat1 = _lonlat(east, north)
    w, s, e, n = BRAZIL_BBOX
    if lon1 < w or lon0 > e or lat1 < s or lat0 > n:
        return None
    return uf.lower(), z, x, y


def _download(square: Square) -> Optional[bytes]:
    global _cache_bytes
    session = getattr(_local, "session", None)
    if session is None:
        session = _local.session = requests.Session()
        session.headers["User-Agent"] = SICAR_USER_AGENT
    uf, z, x, y = square
    try:
        r = session.get(f"{sicar.SICAR_RELAY}/tile/{uf}/{z}/{x}/{y}.png",
                        headers=sicar._relay_headers(), timeout=(5, 30))
    except requests.RequestException as exc:
        logger.warning("CAR map image failed: %s", type(exc).__name__)
        return None
    # A GeoServer error comes as XML with HTTP 200: only a real image is kept.
    if r.status_code != 200 or not r.content.startswith(_PNG):
        logger.warning("CAR map image refused: HTTP %d", r.status_code)
        return None
    with _lock:
        if square not in _cache:
            _cache[square] = r.content
            _cache_bytes += len(r.content)
        while _cache_bytes > MAX_CACHE_BYTES:
            _cache_bytes -= len(_cache.popitem(last=False)[1])
    return r.content


async def fetch(square: Square) -> Optional[bytes]:
    with _lock:
        if square in _cache:
            _cache.move_to_end(square)
            return _cache[square]
    job = _running.get(square)
    if job is None:
        if len(_running) >= MAX_PENDING:
            return None
        job = asyncio.get_running_loop().run_in_executor(_pool, _download, square)
        _running[square] = job
        job.add_done_callback(lambda _: _running.pop(square, None))
    return await asyncio.shield(job)               # one visitor leaving stops nobody else
