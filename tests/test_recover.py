"""services/recover.py: the usual percentage, the squares and the suggested order."""

import base64
import re
import sys
from pathlib import Path

import numpy as np
import pytest
import shapely
from pyproj import Transformer
from shapely.geometry import box
from shapely.ops import transform

from camposcope.services import recover as R
from camposcope.services import recover_species as Sp
from camposcope.services import springs
from camposcope.translations import en, pt


@pytest.mark.parametrize("uf, lat, lon, expected", [
    ("MT", -15, -56, True), ("PA", -3, -48, True), ("TO", -10, -48, True), ("TO", -13.2, -48, False),
    ("GO", -12.8, -47, True), ("GO", -16, -49, False), ("MA", -7, -46, True), ("MA", -4, -43, False),
    ("SP", -22, -48, False), ("", -10, -50, False)])
def test_legal_amazon_follows_the_law(uf, lat, lon, expected):
    assert R.in_legal_amazon(uf, lat, lon) is expected


@pytest.mark.parametrize("legend, contact, kind", [
    ("Floresta Ombrófila Densa", "", "forest"), ("Savana", "", "cerrado"), ("Savana-Estépica", "", "other"),
    ("Estepe", "", "grassland"), ("Contato (Ecótono e Encrave)", "Contato Savana/Floresta Estacional", "mixed"),
    ("Contato (Ecótono e Encrave)", "Contato Floresta Ombrófila/Floresta Estacional", "forest"),
    ("Contato (Ecótono e Encrave)", "Contato Floresta Ombrófila/Formações Pioneiras", "mixed")])
def test_vegetation_kind(legend, contact, kind):
    assert R.vegetation_kind(legend, contact) == kind


def test_usual_percentage():
    assert R.usual_reserve(False, {"forest": 9})["pct"] == 20
    forest = R.usual_reserve(True, {"forest": 100}, "Amazônia")
    assert (forest["pct"], forest["unusual"], forest["sure"]) == (80, [50], True)
    assert R.usual_reserve(True, {"cerrado": 100}, "Cerrado")["unusual"] == []
    assert R.usual_reserve(True, {"forest": 50, "cerrado": 50}, "Amazônia")["pct"] == 57.5
    mixed = R.usual_reserve(True, {"mixed": 100}, "Cerrado")
    assert (mixed["pct"], mixed["unusual"], mixed["sure"]) == (35, [80], False)
    assert R.usual_reserve(True, {}, "Amazônia")["pct"] == 80


def grid(native, mine=None, river=None):
    native = np.asarray(native, float)
    rows, cols = native.shape
    x0, y1 = 500_000.0, 8_600_000.0
    none = np.zeros_like(native)
    return R.Grid(x0=x0, y1=y1, crs=R.sirgas_utm(-57, -12.6), geom=box(x0, y1 - rows * 100, x0 + cols * 100, y1),
                  inside=np.ones_like(native) if mine is None else np.asarray(mine, float), native=native,
                  native_2008=native, lost=none, steep=none, sloping=none, strip_old=none,
                  strip=none if river is None else np.asarray(river, float))


def two_patches(gap):
    native = np.zeros((9, 4 + gap))
    native[3:6, :2] = native[3:6, -2:] = 1
    return native


def test_the_link_is_the_shortest_way_between_two_patches():
    g = grid(two_patches(5))
    found = R.links(g.native >= 0.5, g.mine, g.river)
    assert found.sum() == 5 and set(np.where(found)[1]) == {2, 3, 4, 5, 6}


def test_no_link_across_the_neighbour_or_beyond_the_longest_gap():
    g = grid(two_patches(5))
    mine = np.ones_like(g.native)
    mine[:, 4] = 0
    assert not R.links(g.native >= 0.5, mine.astype(bool), g.river).any()
    far = grid(two_patches(R.MAX_LINK_M // R.CELL_M + 2))
    assert not R.links(far.native >= 0.5, far.mine, far.river).any()


def test_hectares_are_by_area_and_the_plan_never_uses_more_than_there_is():
    river = np.zeros((9, 9))
    river[8] = 0.3
    g = grid(two_patches(5), river=river)
    kinds = R.classify(g)
    s = R.summary(g, kinds, 81.0)
    assert s["native_ha"] == 12 and sum(r["squares"] for r in s["rows"]) == 81
    assert sum(r["ha"] for r in s["rows"]) == pytest.approx(81)
    assert s["strip_ha"] == s["strip_open_ha"] == pytest.approx(2.7)
    below = R.against(81.0, 12.0, 80)
    assert not below["above"] and below["gap_ha"] == pytest.approx(-52.8)
    steps = R.plan(s["rows"], -below["gap_ha"], 0)
    assert [x["from"] for x in steps] == [1, 3, 5, 7, 9]
    assert sum(x["ha"] for x in steps) == pytest.approx(26.4, abs=0.3)          # ten years: half
    assert steps[0]["parts"][0]["kind"] == R.RIVER
    for kind in (R.RIVER, R.LINK, R.EDGE):
        used = sum(p["ha"] for x in steps for p in x["parts"] if p["kind"] == kind)
        assert used <= next(r["ha"] for r in s["rows"] if r["kind"] == kind) + 0.3
    assert {p["kind"] for x in R.plan(s["rows"], 0, 0) for p in x["parts"]} <= {R.RIVER, R.LINK}


@pytest.mark.parametrize("now, then, modules, target, before, after", [
    (30, 40, 10, 80, 40, 10),       # large: the percentage; 40 were missing in 2008, 10 went after it
    (50, 90, 10, 80, 0, 30),        # large, above it in 2008: all that is missing came later
    (60, 40, 10, 80, 20, 0),        # large, and some grew back
    (30, 40, 4, 40, 0, 10),         # up to 4 modules: the vegetation of 2008
    (45, 40, 3, 40, 0, 0),
    (70, 90, 2, 80, 0, 10),         # up to 4 modules but above the percentage in 2008: the percentage
    (30, 40, 0, 80, 40, 10),        # modules unknown: the percentage
])
def test_what_is_missing_is_told_apart_by_2008(now, then, modules, target, before, after):
    r = R.reference(100, now, then, 80, modules)
    assert (r["target_ha"], r["missing_2008"], r["missing_after"]) == (target, before, after)
    assert r["missing_ha"] == before + after == max(0, target - now)


def test_the_plan_takes_what_was_cleared_after_2008_whole():
    rows = [{"kind": k, "ha": 100.0} for k in R.KINDS]
    steps = R.plan(rows, 40, 10)
    assert [s["ha"] for s in steps] == [6.0] * 5            # a tenth of 40 and a fifth of 10
    assert [s["ha"] for s in R.plan(rows, 1, 0, strips=20)] == [4.0] * 5
    assert [R.old_strip(m)[0] for m in (0.5, 1.5, 4, 4.1)] == [5, 8, 15, 20]


def test_squares_cleared_after_2008_come_before_the_links():
    g = grid(two_patches(5))
    g.native_2008 = g.native.copy()
    g.native_2008[4, 2:5] = 1
    kinds = R.classify(g)
    assert (kinds == R.KINDS.index(R.RECENT)).sum() == 3 and (kinds == R.KINDS.index(R.LINK)).any()


def test_share_inside_measures_the_area():
    geom = box(500_050, 8_599_750, 500_250, 8_599_950)
    share = R.share_inside(geom, 500_000, 8_600_000, 5, 5)
    assert share.sum() == pytest.approx(4.0) and share[0, 0] == pytest.approx(0.25)


def test_the_frame_surrounds_the_property_and_has_a_limit():
    x0, y1, cols, rows, cell = R.frame(box(500_030, 8_599_000, 501_000, 8_600_000))
    assert cell == 100
    assert x0 <= 498_030 and y1 >= 8_602_000 and x0 + cols * 100 >= 503_000 and y1 - rows * 100 <= 8_597_000
    with pytest.raises(R.TooLarge):
        R.frame(box(0, 0, 300_000, 300_000))


@pytest.mark.parametrize("side, cell", [(27_000, 100), (30_000, 150), (42_000, 150), (45_000, 200), (58_000, 200),
                                        (60_000, 500), (260_000, 500)])
def test_larger_areas_get_larger_squares(side, cell):
    x0, y1, cols, rows, found = R.frame(box(500_030, 8_000_030, 500_030 + side, 8_000_030 + side))
    assert found == cell and x0 % cell == y1 % cell == 0
    assert x0 <= 498_030 and x0 + cols * cell >= 502_030 + side and y1 - rows * cell <= 7_998_030
    assert cols * rows <= (R.MAX_SQUARES if cell == 500 else R.GOOD_SQUARES)


def test_covered_area_is_exact_and_agrees_with_the_points():
    strip = shapely.LineString([(500_010, 8_599_990), (500_400, 8_599_300), (500_900, 8_599_500)]).buffer(30)
    for cell, n in ((100, 10), (150, 7), (200, 5), (500, 2)):
        share = R.share_covered(strip, 500_000, 8_600_000, n, n, cell)
        inside = strip.intersection(box(500_000, 8_600_000 - n * cell, 500_000 + n * cell, 8_600_000))
        assert share.sum() * cell ** 2 == pytest.approx(inside.area, rel=1e-5) and share.max() <= 1
    points = R.share_inside(strip, 500_000, 8_600_000, 10, 10, 20)
    assert np.abs(points - R.share_covered(strip, 500_000, 8_600_000, 10, 10, 100)).max() < 0.03
    assert not R.share_covered(shapely.Polygon(), 0, 0, 3, 3, 200).any()


def test_patches_and_links_keep_their_real_size_in_larger_squares():
    """5 ha and 1 km, whatever the squares: two squares of 4 ha are enough, five of 200 m the longest way."""
    def found(gap, cell):
        g = grid(two_patches(gap))
        return R.links(g.native >= 0.5, g.mine, g.river, cell).any()
    assert found(5, 200) and not found(6, 200)
    assert found(2, 500) and not found(3, 500)
    small = np.zeros((3, 5))
    small[1, 0] = small[1, 4] = 1
    g = grid(small)
    assert not R.links(small >= 0.5, g.mine, g.river, 200).any() and R.links(small >= 0.5, g.mine, g.river, 250).any()


def test_the_picture_covers_the_property():
    g = grid(two_patches(5))
    out = R.picture(g, R.classify(g))
    assert base64.b64decode(out["url"].split(",")[1]).startswith(b"\x89PNG")
    (south, west), (north, east) = out["bounds"]
    back = Transformer.from_crs(g.crs, 4326, always_xy=True).transform
    assert box(west, south, east, north).contains(transform(back, g.geom))


def test_the_page_never_gives_a_verdict():
    for table in (vars(pt), vars(en)):
        texts = [v for k, v in _texts(table).items() if k.startswith("rec_")]
        assert len(texts) > 50
        for text in texts:
            assert not re.search(r"irregular|regulariz|consolidad|passivo|déficit|deficit|ilegal|illegal|vender|\bsell\b", text, re.I)


def _texts(table):
    if "rec_title" in table:
        return table
    return next(v for v in table.values() if isinstance(v, dict) and "rec_title" in v)


def test_only_plants_native_to_the_state_and_the_biome():
    entry = {"form": "tree", "states": {"PR", "SC"}, "biomes": {"Mata Atlântica"}}
    assert Sp.native_here(entry, "PR", "Mata Atlântica")
    assert not Sp.native_here(entry, "BA", "Mata Atlântica")
    assert not Sp.native_here(entry, "PR", "Pampa")
    assert not Sp.native_here(None, "PR", "Mata Atlântica") and not Sp.native_here({"form": ""}, "PR", "Mata Atlântica")


def test_plant_forms_names_and_one_of_each_genus():
    assert Sp.plant_form(["Árvore", "Arbusto"]) == "tree" and Sp.plant_form(["Erva"]) == "small"
    assert Sp.plant_form(["Liana/volúvel/trepadeira"]) == "" and Sp.plant_form(["Erva"], ["Epífita"]) == ""
    rows = [{"language": "eng", "vernacularName": "x"}, {"language": "por", "vernacularName": "Sangue---de---boi"},
            {"language": "por", "vernacularName": "ucuuba"}, {"language": "por", "vernacularName": "outra"}]
    assert Sp.portuguese_name(rows) == "sangue-de-boi, ucuuba"
    names = [r["name"] for r in Sp.varied([{"name": "Inga edulis"}, {"name": "Inga vera"}, {"name": "Cedrela fissilis"}])]
    assert names == ["Inga edulis", "Cedrela fissilis"]


def test_rivers_fall_back_to_the_country_map(monkeypatch):
    asked = []

    def layer(name, bounds):
        asked.append(name)
        if name.startswith("BC25_"):
            raise ValueError("no answer")
        return ["line"]

    monkeypatch.setattr(R, "_river_layer", layer)
    assert R._fetch_rivers((0, 0, 1, 1), "RJ") == (["line"], 250) and len(asked) == 2
    assert R._fetch_rivers((0, 0, 1, 1), "SC") == (["line"], 25)
    assert R._fetch_rivers((0, 0, 1, 1), "BA") == (["line"], 250)


def test_many_springs_are_spread_and_not_cut_off(monkeypatch):
    monkeypatch.setattr(R, "MAX_POINTS", 10)
    some = R.spread(list(range(95)))
    assert len(set(some)) == 10 and some[0] == 0 and some[-1] == 94
    assert R.spread([1, 2]) == [1, 2]


def test_a_full_answer_of_rivers_is_asked_again_in_quarters(monkeypatch):
    """The service stops at MAX_RIVERS without saying so."""
    every = [shapely.LineString([(x + 0.4, y + 0.4), (x + 0.6, y + 0.6)]) for x in range(8) for y in range(8)]
    every.append(shapely.LineString([(0, 4), (8, 4.01)]))         # in all four quarters, counted once

    def layer(_name, bounds):
        return [line for line in every if line.intersects(box(*bounds))][:R.MAX_RIVERS]

    monkeypatch.setattr(R, "_river_layer", layer)
    monkeypatch.setattr(R, "MAX_RIVERS", 20)
    lines, scale = R._fetch_rivers((0, 0, 8, 8), "AM")
    assert scale == 250 and len(lines) == 65 and {x.wkb for x in lines} == {x.wkb for x in every}
    monkeypatch.setattr(R, "MAX_RIVERS", 1)
    with pytest.raises(ValueError):
        R._fetch_rivers((0, 0, 8, 8), "AM")


def test_springs_are_read_from_the_packed_file(tmp_path, monkeypatch):
    lon, lat = np.array([-43.101, -43.099, -43.0501]), np.array([-22.201, -22.199, -22.3])
    gx, gy = np.floor((lon + 180) * 10).astype(int), np.floor((lat + 90) * 10).astype(int)
    xy = np.round(np.c_[(lon + 180) * 10 - gx, (lat + 90) * 10 - gy] * 65535).astype("u2")
    key = gy * 3600 + gx
    order = np.argsort(key, kind="stable")
    cells, starts = np.unique(key[order], return_index=True)
    np.savez_compressed(tmp_path / "s.npz", cells=cells, starts=np.r_[starts, 3], xy=xy[order],
                        municipalities=np.array([3303906]))
    monkeypatch.setattr(springs, "SPRINGS_FILE", str(tmp_path / "s.npz"))
    monkeypatch.setattr(springs, "_data", None)
    found = springs.inside(-43.11, -22.21, -43.09, -22.19)
    assert found == pytest.approx(np.array([[-43.101, -22.201], [-43.099, -22.199]]), abs=2e-6)
    assert len(springs.inside(-50, -10, -49.9, -9.9)) == 0
    assert springs.covers("3303906", found[:0]) and not springs.covers("5103403", found)
    assert springs.covers("", found) and not springs.covers("", found[:0])
    monkeypatch.setattr(springs, "_data", None)


@pytest.mark.parametrize("lang", ["pt", "en"])
@pytest.mark.parametrize("square", [False, True])
def test_the_file_says_what_the_page_says(lang, square, monkeypatch):
    sys.path.insert(0, str(Path(__file__).parent))
    from test_report import IMOVEL, SQUARE

    from camposcope import report_kit as rk
    from camposcope.services import recover_report as F
    from camposcope.translations import get_translations

    t = get_translations(lang)
    g = grid(two_patches(5))
    picture = R.picture(g, R.classify(g))
    geom = shapely.geometry.mapping(transform(Transformer.from_crs(g.crs, 4326, always_xy=True).transform, g.geom))
    kinds = [{"name": t["rec_kind_native"], "color": "#1b7837", "squares": "12", "ha": "12,0"}]
    view = dict(native="N1", native_2008="N2", change="CH", reference="REF", result="RES", law_2008="L8", law_after="LA", strip_2008="ST8",
                chosen="80 %", dates=[{"what": "x", "then": "1", "now": "2"}], usual="U", why="W", chosen_usual=True, compare="C", above=True, mark="80 %",
                small=False, square="2.25", order_note="ORDER", kinds=kinds, springs="SPRINGS", rivers="RIVERS", strip="", steep="STEEP",
                protect_note="P", steps=[{"years": "1", "what": "x", "ha": "2 ha"}], steps_note="S")
    species = dict(where="WHERE", open="", none=False, small=[], animals=[],
                   tree=[{"name": "Inga vera", "common": "", "records": "3"}])
    frame = F.MapView.from_geojson([geom], "full")
    figure = rk.MapFigure(rk.MapComposition(view=frame, overlays=[F.squares_on(frame, picture)]), "map")
    monkeypatch.setattr("camposcope.services.ee_client.get_ee", lambda: (_ for _ in ()).throw(RuntimeError("off")))
    made = F.recover_map(geom, picture, [], kinds, t, view["square"])
    assert "2.25 ha" in made.caption and "{" not in made.caption
    zones_geojson = {"features": [{"geometry": geom, "properties": {"role": "property"}}]}
    rep = F.build(view=view, species=species, figure=figure, t=t, lang=lang, imovel=SQUARE if square else IMOVEL,
                  zones=[], zones_geojson=zones_geojson, area_calculada_ha=81.0)
    keys = [s.key for s in rep.sections]
    assert keys[:3] == ["disclosure", "identification", "native"] and keys[-1] == "sources"
    assert ("reserve" in keys, "cra" in keys, "steps" in keys) == (not square,) * 3
    assert t["rec_notice"] in [b.text for b in rep.blocks() if isinstance(b, rk.Callout)]
    texts = [b.text for b in rep.blocks() if isinstance(b, rk.Paragraph)]
    assert {"N1", "ORDER", "SPRINGS", "RIVERS", "WHERE"} <= set(texts)
    assert rk.render_pdf(rep).startswith(b"%PDF") and b"SPRINGS" in rk.render_html(rep)
    assert F.filename(IMOVEL, "pdf").startswith("camposcope_recuperar_")


def test_images_stay_near_the_property(monkeypatch):
    from camposcope.services import recover_images as I
    from camposcope.translations import get_translations

    spec = {"id": "x", "url": "u", "opacity": 0.75, "z_index": 10}
    monkeypatch.setattr(I, "get_ee", lambda: None)
    monkeypatch.setattr(I, "_classes", lambda year, g: [3, 15])
    monkeypatch.setattr(I.layers, "mapbiomas_year_spec", lambda year: dict(spec))
    geom = shapely.geometry.mapping(box(-50, -10, -49.9, -9.9))
    made = I.build("cover_2008", geom)
    assert made["spec"]["min_zoom"] >= 10 and made["spec"]["bounds"] == [[pytest.approx(-10.1), pytest.approx(-50.1)],
                                                                         [pytest.approx(-9.8), pytest.approx(-49.8)]]
    assert made["spec"]["z_index"] < 10                      # under the CAR outlines
    monkeypatch.setattr(I.spot, "coverage", lambda g: ({"has_coverage": False}, None))
    assert I.build("spot", geom) == {"spec": None, "empty": True}
    with pytest.raises(ValueError):
        I.build("anything", geom)
    for lang in ("pt", "en"):
        assert all(get_translations(lang)["rec_img_" + (k or "none")] for k in ("", *I.IMAGES))


def test_the_2008_landsat_day_is_not_after_the_cutoff(monkeypatch):
    from camposcope.services import clear_scene as C

    monkeypatch.setattr(C, "get_ee", lambda: None)
    monkeypatch.setitem(__import__("sys").modules, "ee", type("E", (), {"Geometry": staticmethod(lambda g: g)}))
    seen = {}

    def days(family, first, last, region, area):
        seen.update(family=family, first=first, last=last)
        return [{"date": d, "craft": "LANDSAT_5", "snow": 0} for d in ("2008-06-01", "2008-08-01")]
    monkeypatch.setattr(C, "_days", days)
    monkeypatch.setattr(C, "clearest", lambda d, **k: d[-1] if d else None)
    got = C.latest(shapely.geometry.mapping(box(-50, -10, -49.9, -9.9)), "landsat", until="2008-07-22")
    assert got["date"] == "2008-06-01" and seen == {"family": "landsat", "first": 2007, "last": 2008}


def test_large_areas_are_read_in_bands_that_join_up(monkeypatch):
    """The bands together are the same picture as one request."""
    import ee

    asked = []

    class Anything:
        def __getattr__(self, name):
            return lambda *a, **k: self

    def pixels(request):
        g = request["grid"]
        w, h, top = g["dimensions"]["width"], g["dimensions"]["height"], g["affineTransform"]["translateY"]
        asked.append(w * h)
        out = np.zeros((h, w), dtype=[("native", "u1")])
        out["native"] = (((9_000_000 - top) / 25 + np.arange(h)) // 20 % 2)[:, None]
        return out

    for name in ("Image", "ImageCollection", "Terrain"):
        monkeypatch.setattr(ee, name, type("E", (), {"__new__": lambda cls, *a: Anything(), "cat": lambda *a: Anything(),
                                                      "slope": lambda *a: Anything()}))
    monkeypatch.setattr(ee.data, "computePixels", pixels)
    monkeypatch.setattr(R, "MAX_READ", 60_000)
    share = R._fetch_shares(0, 9_000_000, 30, 41, "EPSG:31982", 500)["native"]
    assert share.shape == (41, 30) and len(asked) == 9 and max(asked) <= 60_000
    assert (share == (np.arange(41) % 2)[:, None]).all()
