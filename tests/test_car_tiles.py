"""The CAR map images through the relay: only real map squares, inside Brazil."""

from __future__ import annotations

import importlib.util
from pathlib import Path
from urllib.parse import parse_qs

import pytest
from starlette.applications import Starlette
from starlette.testclient import TestClient

from camposcope import api
from camposcope.services import car_tiles, sicar

H = car_tiles._HALF
PNG = b"\x89PNG\r\n\x1a\n" + b"0" * 50
SQUARE = ("mt", 12, 1416, 2190)


def _params(z=12, x=1416, y=2190, uf="mt", **over):
    side = 2 * H / 2 ** z
    w, n = -H + x * side, H - y * side
    return {"service": "WMS", "request": "GetMap", "layers": f"sicar:sicar_imoveis_{uf}", "width": "256",
            "height": "256", "srs": "EPSG:3857", "bbox": f"{w},{n - side},{w + side},{n}", **over}


def _relay():
    spec = importlib.util.spec_from_file_location("car_relay_t", Path(__file__).resolve().parents[1] / "relay" / "main.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_a_map_square_is_recognised():
    assert car_tiles.parse(_params()) == SQUARE
    assert car_tiles.parse(_params(z=18, x=90650, y=140190))[1] == 18


@pytest.mark.parametrize("bad", [
    {"layers": "other:layer"}, {"layers": "sicar:sicar_imoveis_xx"}, {"width": "4096"}, {"bbox": "1,2,3"},
    {"bbox": "a,b,c,d"}, {"bbox": "nan,nan,nan,nan"}, {"bbox": "0,0,inf,inf"}, {"bbox": "-6100000,-1400000,-6090000,-1390000"}])
def test_anything_else_is_refused(bad):
    assert car_tiles.parse(_params(**bad)) is None


def test_far_zooms_and_places_outside_brazil_are_refused():
    assert car_tiles.parse(_params(z=7, x=44, y=68)) is None
    assert car_tiles.parse(_params(z=12, x=700, y=1400)) is None       # British Columbia


def test_the_relay_builds_the_same_square():
    relay = _relay()
    q = {k: v[0] for k, v in parse_qs(relay.tile_query("/tile/mt/12/1416/2190.png")).items()}
    assert car_tiles.parse(q) == SQUARE
    for path in ("/tile/mt/7/1/1.png", "/tile/mt/12/5000/1.png", "/tile/mtx/12/1/1.png", "/tile/mt/12/1/1.png/x"):
        assert relay.tile_query(path) == ""


@pytest.fixture()
def site(monkeypatch):
    calls, answer = [], {"status": 200, "body": PNG}

    class Session:
        headers: dict = {}

        def get(self, url, **kw):
            calls.append(url)
            return type("R", (), {"status_code": answer["status"], "content": answer["body"]})()

    monkeypatch.setattr(sicar, "SICAR_RELAY", "https://relay.test")
    monkeypatch.setattr(sicar, "_relay_headers", lambda: {})
    monkeypatch.setattr(car_tiles.requests, "Session", Session)
    monkeypatch.setattr(car_tiles, "_local", type("L", (), {})())
    car_tiles._cache.clear()
    app = Starlette()
    api.register(type("A", (), {"_api": app})())
    with TestClient(app) as client:
        yield client, calls, answer
    car_tiles._cache.clear()


def test_an_image_is_served_and_kept(site):
    client, calls, _ = site
    for _ in range(2):
        r = client.get(sicar.TILE_PATH, params=_params())
        assert (r.status_code, r.content) == (200, PNG)
        assert "max-age" in r.headers["cache-control"]
    assert calls == ["https://relay.test/tile/mt/12/1416/2190.png"]


def test_an_error_page_is_neither_shown_nor_kept(site):
    client, calls, answer = site
    answer["body"] = b"<ServiceException/>"
    r = client.get(sicar.TILE_PATH, params=_params())
    assert r.status_code == 503 and r.headers["cache-control"] == "no-store"
    answer["body"] = PNG
    assert client.get(sicar.TILE_PATH, params=_params()).status_code == 200


def test_the_layer_address_follows_the_relay(monkeypatch):
    monkeypatch.setattr(sicar, "SICAR_RELAY", "")
    assert sicar.wms_layer_spec("MT")["url"] == sicar.SICAR_WMS
    monkeypatch.setattr(sicar, "SICAR_RELAY", "https://relay.test")
    assert sicar.wms_layer_spec("MT")["url"] == sicar.TILE_PATH
