"""The share image: it names no property unless the reader chose so, and repeats the page's numbers."""

from __future__ import annotations

import io
import re
import struct
from datetime import datetime, timezone

import pytest
from PIL import Image
from camposcope.canada.state import CanadaState
from camposcope.config.citation import APP_URL
from camposcope.config.cover_groups import COLORS
from camposcope.report_kit import maps as kmaps
from camposcope.report_kit import share
from camposcope.services import cover_summary, ee_client
from camposcope.services import share_image as si
from camposcope.state import AppState
from camposcope.state._imovel import PROPERTY_RESULT_DEFAULTS

from .test_link import _Page

CODE, PID = "MT-0000000-" + "0A1B2C3D" * 4, "001-002-003"
LAT, LON = -12.43217, -55.61234
CA_LAT, CA_LON = 49.87654, -119.43234


def _shape(lat, lon, d=0.004):
    return {"type": "Polygon", "coordinates": [[[lon - d, lat - d], [lon + d, lat - d], [lon + d, lat + d],
                                               [lon - d, lat + d], [lon - d, lat - d]]]}


def _zones(home):
    return [{"zone_key": home, "zone_label": "Imóvel", "zone_kind": "property", "radius_m": None, "area_ha": 100.0},
            {"zone_key": "ring", "zone_label": "0 – 500 m", "zone_kind": "ring", "radius_m": 500, "area_ha": 300.0}]


def _rows(home, classes):
    return [{"zone_key": z, "zone_label": z, "year": y, "class_id": c, "area_ha": ha}
            for z in (home, "ring") for c, pair in classes.items() for y, ha in zip((2011, 2025), pair)]


def _brazil(**more):
    return AppState, _Page(
        AppState, imovel={"kind": "imovel", "cod_imovel": CODE, "uf": "MT", "municipio": "Vera"},
        imovel_geojson=_shape(LAT, LON), address_point=[LAT, LON], zones=_zones("imovel"), lang="pt",
        history_rows=_rows("imovel", {3: (81.3, 20.4), 15: (18.7, 9.1), 39: (0.0, 70.5)}), **more)


def _canada(kind="parcel", **more):
    return CanadaState, _Page(
        CanadaState, parcel={"kind": kind, "identifier": PID, "municipality": "Kelowna, City of",
                             "centroid_lat": CA_LAT, "centroid_lon": CA_LON, "click_lat": CA_LAT,
                             "click_lon": CA_LON},
        parcel_geojson=_shape(CA_LAT, CA_LON), zones=_zones("parcela"), language="en",
        history_rows=_rows("parcela", {110: (33.3, 12.5), 122: (66.7, 87.5)}), **more)


BOTH = pytest.mark.parametrize("make", [_brazil, _canada])


@pytest.fixture
def drawn(monkeypatch):
    """Builds an image without Earth Engine and keeps everything the kit was handed."""
    seen = []

    class _Image:
        def __getattr__(self, name):
            return lambda *a, **k: self

    def picture(image, view, fmt="png", **kw):
        seen.append(kw.get("cache_key", ""))
        out = io.BytesIO()
        Image.new("RGB", (view.px_w, view.px_h), COLORS["forest"]).save(out, "PNG")
        return out.getvalue()

    monkeypatch.setattr(ee_client, "get_ee", lambda: None)
    monkeypatch.setattr("ee.Reducer.mode", lambda: None, raising=False)
    monkeypatch.setattr(kmaps, "fetch_thumbnail", picture)
    monkeypatch.setattr(kmaps, "imagery_backdrop", lambda *a, **k: (_Image(), ""))
    for name in ("render_share", "render_map_image"):
        real = getattr(share, name)
        monkeypatch.setattr(si.rk, name, lambda *a, _r=real, **k: seen.append((a, k)) or _r(*a, **k))
    monkeypatch.setattr(si, "_cover_image", lambda *a: (_Image(), {}))
    return seen


def _request(made):
    state, page = made
    return state._share_image_page(page), state._share_image_request(page)


def _chunks(png: bytes):
    at, out = 8, []
    while at < len(png):
        size, = struct.unpack(">I", png[at:at + 4])
        out.append(png[at + 4:at + 8].decode())
        at += size + 12
    return out


def _numbers(value, out=None):
    """Every float in a structure, to look for coordinates that a text search would miss."""
    out = [] if out is None else out
    if isinstance(value, float):
        out.append(value)
    elif isinstance(value, dict):
        [_numbers(v, out) for v in value.values()]
    elif isinstance(value, (list, tuple)):
        [_numbers(v, out) for v in value]
    elif hasattr(value, "__dataclass_fields__"):
        [_numbers(getattr(value, f), out) for f in value.__dataclass_fields__]
    return out


@BOTH
@pytest.mark.parametrize("kind", si.KINDS)
def test_the_default_image_names_no_property(make, kind, drawn):
    page, req = _request(make())
    data, name = si.build(page, req, kind)
    given = repr((req, drawn, name))
    for secret in (CODE, PID, PID.replace("-", ""), "Kelowna", "?car", "?pid", "lat=", "lon="):
        assert secret not in given
    lat, lon = (LAT, LON) if make is _brazil else (CA_LAT, CA_LON)
    for text in (str(abs(lat))[:5], str(abs(lon))[:6]):              # to two decimals, about 1 km
        assert text not in given
    x, y = kmaps.to_merc(lon, lat)
    for n in _numbers([req, [d for d in drawn if isinstance(d, tuple)]]):
        assert min(abs(n - v) for v in (lat, lon)) > 0.001 and min(abs(n - v) for v in (x, y)) > 100
    assert req.link == APP_URL and not req.code and req.outline is None
    call = drawn[-1][0][0]
    comp = call if kind == "map" else call.map
    assert not comp.vectors and comp.clip_to is None and comp.backdrop is None
    # the place is in the picture, and not in its middle
    fx, fy = comp.view.to_frac(lon, lat)
    assert 0 < fx < 1 and 0 < fy < 1 and max(abs(fx - 0.5), abs(fy - 0.5)) > 0.01
    assert set(_chunks(data)) == {"IHDR", "IDAT", "IEND"} and not Image.open(io.BytesIO(data)).info
    assert re.fullmatch(r"camposcope_(imagem|image|mapa|map)(_\d+x\d+)?_\d{8}-\d{4}\.png", name)


@BOTH
def test_naming_it_is_a_choice(make, drawn):
    page, req = _request(make(share_image_named=True))
    code = CODE if make is _brazil else PID
    data, name = si.build(page, req, "phone")
    assert req.code == code and code in name and req.outline
    assert ("?car=" + CODE if make is _brazil else "pid=" + PID) in req.link
    assert set(_chunks(data)) == {"IHDR", "IDAT", "IEND"}


def test_the_choice_is_off_and_forgotten_with_the_property():
    assert AppState.get_fields()["share_image_named"].default is False
    assert PROPERTY_RESULT_DEFAULTS["share_image_named"] is False
    _, page = _canada(share_image_named=True)
    CanadaState._clear_analysis_results(page)
    assert page.share_image_named is False


@pytest.mark.parametrize("kind", ["park", "square"])
def test_only_a_parcel_can_be_named(kind):
    _, req = _request(_canada(kind, share_image_named=True))
    assert not req.code and req.outline is None and req.link == APP_URL
    assert PID not in repr(req)


@BOTH
def test_the_numbers_are_the_page_s(make):
    page, req = _request(make())
    state, p = make()
    lang = getattr(p, "lang", None) if make is _brazil else p.language
    home = p.zones[0]["zone_key"]
    said = cover_summary.result(p.history_rows, p.zones, home, "imovel" if make is _brazil else "parcel",
                                page.scheme, lang)
    card = si.build_card(page, req, "phone")
    assert card.sentence == said["sentence"].replace(" %", "%")
    by = {r["label"]: r for r in said["then_now"]}
    assert card.numbers
    for n in card.numbers:
        row = by[n.label]
        assert (n.then_text, n.now_text) == tuple(row[k].replace(" %", "%") for k in ("text_a", "text_b"))
    assert (card.then_label, card.now_label) == ("2011", "2025") and card.brand == "UmaTerra · Camposcope"


def test_the_region_is_the_same_for_every_property_around():
    """The middle of the map is a grid point, so it says nothing about which property it was."""
    step = 0.009                                        # about 1 km
    near = {si.region_of(LAT + i * step, LON + j * step) for i in range(-9, 10) for j in range(-9, 10)}
    assert 9 <= len(near) <= 25                         # 361 places, 18 km across, a few frames


def test_no_result_no_image():
    state, page = _brazil()
    page.history_rows = []
    with pytest.raises(si.ShareImageError):
        state._share_image_request(page)


def test_a_missing_map_keeps_the_rest(monkeypatch):
    monkeypatch.setattr(ee_client, "get_ee", lambda: (_ for _ in ()).throw(RuntimeError("down")))
    page, req = _request(_brazil())
    assert Image.open(io.BytesIO(si.share_png(page, req, "link"))).size == (1200, 630)


def test_file_name_of_the_day():
    _, req = _request(_brazil())
    when = datetime(2026, 12, 30, 9, 5, tzinfo=timezone.utc)
    assert si.filename(req, "map", when) == "camposcope_mapa_20261230-0905.png"
    assert si.filename(req, "phone", when) == "camposcope_imagem_1080x1350_20261230-0905.png"
