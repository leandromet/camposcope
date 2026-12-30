"""The rules that write the top of the land-cover tab (services/cover_summary.py)."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

from camposcope.config.cover_groups import MAPBIOMAS_SCHEME as SCHEME  # noqa: E402
from camposcope.services import cover_summary as cs  # noqa: E402
from test_report_c4 import _violations  # noqa: E402

FOREST, PASTURE, SOY, CLOUD = 3, 15, 39, 27
ZONES = [{"zone_key": "imovel", "zone_label": "Imóvel", "zone_kind": "property", "radius_m": None},
         {"zone_key": "r1", "zone_label": "0 – 500 m", "zone_kind": "ring", "radius_m": 500},
         {"zone_key": "r2", "zone_label": "500 m – 5 km", "zone_kind": "ring", "radius_m": 5000}]


def _rows(zone, **years):
    """``y1985={FOREST: 60, PASTURE: 40}`` -> result rows, in hectares."""
    return [{"zone_key": zone, "zone_label": zone, "year": int(y[1:]), "class_id": c, "area_ha": ha}
            for y, classes in years.items() for c, ha in classes.items()]


def _result(rows, active="imovel", kind="imovel", lang="pt"):
    return cs.result(rows, ZONES, active, kind, SCHEME, lang)


STEADY = _rows("imovel", y1985={FOREST: 61, PASTURE: 39}, y2005={FOREST: 58, PASTURE: 42},
               y2025={FOREST: 55, PASTURE: 45})


def test_same_main_cover_at_both_ends():
    assert _result(STEADY)["sentence"] == (
        "Floresta era a principal cobertura no imóvel em 1985 (61 %) e em 2025 (55 %).")
    assert _result(STEADY, lang="en")["sentence"] == (
        "Forest was the main cover on the property in 1985 (61%) and in 2025 (55%).")


def test_a_change_of_main_cover_names_both():
    rows = _rows("imovel", y1985={FOREST: 90, SOY: 10}, y2025={FOREST: 20, SOY: 80})
    assert _result(rows, lang="en")["sentence"] == (
        "In 1985, the main cover on the property was forest (90%); in 2025, crops (80%).")


@pytest.mark.parametrize("middle, says", [(64, ""), (66, "reached 66% in 2004, its highest point"),
                                          (51, ""), (50, "was at 50% in 2004, its lowest point")])
def test_a_turn_is_named_only_from_five_points_past_both_ends(middle, says):
    rows = _rows("imovel", y1985={FOREST: 61, PASTURE: 39}, y2004={FOREST: middle, PASTURE: 100 - middle},
                 y2025={FOREST: 55, PASTURE: 45})
    text = _result(rows, lang="en")["sentence"]
    assert (says in text) if says else ("point" not in text)


def test_a_clouded_year_is_neither_an_end_nor_a_low():
    rows = STEADY + _rows("imovel", y1984={CLOUD: 100}, y2010={FOREST: 10, PASTURE: 40, CLOUD: 50})
    assert _result(rows)["sentence"] == _result(STEADY)["sentence"]
    assert _result(_rows("imovel", y1990={CLOUD: 100}))["sentence"] == ""


def test_the_zone_is_named():
    ring = [dict(r, zone_key="r1") for r in STEADY]
    assert "no entorno de 0 – 500 m" in _result(ring, active="r1")["sentence"]
    assert "na área" in _result(STEADY, kind="square")["sentence"]
    assert "on the parcel" in _result(STEADY, kind="parcel", lang="en")["sentence"]


def test_nothing_written_is_a_verdict():
    rows = STEADY + _rows("r1", y1985={FOREST: 1}, y2025={PASTURE: 1})
    for lang, table in cs._T.items():
        assert not any(_violations(text) for text in table.values())
        assert not any(_violations(text) for text in SCHEME.labels[lang].values())
        assert not _violations(_result(rows, lang=lang)["sentence"])
    assert _result([])["sentence"] == ""


# --- the property against its surroundings -----------------------------------
AROUND = (STEADY + _rows("r1", y1985={FOREST: 100}, y2025={FOREST: 10, PASTURE: 90})
          + _rows("r2", y1985={FOREST: 100, PASTURE: 200}, y2025={FOREST: 90, PASTURE: 210}))


def test_the_difference_is_in_points_and_weighs_the_rings_by_area():
    d = _result(AROUND, lang="en")["difference"]
    assert d["number"] == "+30.0" and d["unit"] == "percentage points"      # 55 - 100/400
    assert d["text"] == "Forest in 2025: 55.0% on the property, 25.0% within 5 km around it."
    assert d["before"] == "In 1985, the difference was +11.0 points."       # 61 - 200/400
    assert _result(AROUND)["difference"]["number"] == "+30,0"


def test_the_three_numbers_agree_as_shown():
    rows = (_rows("imovel", y2025={FOREST: 2, PASTURE: 1}) + _rows("r1", y2025={FOREST: 1, PASTURE: 6}))
    d = _result(rows, lang="en")["difference"]
    assert "66.7%" in d["text"] and "14.3%" in d["text"] and d["number"] == "+52.4" and not d["before"]


def test_the_difference_is_the_same_whichever_zone_is_shown():
    assert _result(AROUND, active="r2")["difference"] == _result(AROUND)["difference"]


def test_no_difference_without_a_ring_or_a_year_seen_in_both():
    assert _result(STEADY)["difference"] == {}
    assert _result(STEADY + _rows("r1", y2025={CLOUD: 100}))["difference"] == {}


# --- then and now -----------------------------------------------------------
def test_then_and_now_has_both_ends_of_every_group():
    rows = _result(STEADY + _rows("imovel", y2025={33: 0.4}), lang="en")["then_now"]
    assert [r["label"] for r in rows] == ["Forest", "Pasture", "Water"]
    forest, _, water = rows
    assert (forest["year_a"], forest["year_b"]) == (1985, 2025)
    assert forest["text_a"] == "61.0%" and forest["ha_a"] == "61.0 ha" and forest["change"] == "−6.2"
    assert not water["in_chart"] and water["change"] == "+0.4"          # in the table only
    for end in "ab":
        assert sum(r[f"pct_{end}"] for r in rows) == pytest.approx(100)


def test_then_and_now_needs_two_years():
    assert _result(_rows("imovel", y2025={FOREST: 1}))["then_now"] == []


def test_the_chart_draws_two_dots_on_one_scale():
    from camposcope.components.then_and_now import then_and_now_figure, then_and_now_height

    rows = _result(STEADY)["then_now"]
    fig = then_and_now_figure(rows)
    dots = [t for t in fig.data if t.mode == "markers+text"]
    assert [t.x[0] for t in dots] == pytest.approx([61, 55, 39, 45])
    assert {t.marker.color for t in dots[::2]} == {"#ffffff"}           # the start is hollow
    assert fig.layout.xaxis.range == (-16, 116) and fig.layout.height == then_and_now_height(rows)
    assert then_and_now_figure([]).data == ()
