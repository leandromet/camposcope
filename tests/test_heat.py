"""Ground heat: which cells count, and what is said of them (services/heat.py)."""

from __future__ import annotations

import datetime as dt
import sys
from pathlib import Path

import pytest
from shapely.geometry import shape

sys.path.insert(0, str(Path(__file__).resolve().parent))

from camposcope.canada.state import CanadaState  # noqa: E402
from camposcope.components.heat_chart import DAY, NIGHT, heat_figure  # noqa: E402
from camposcope.services import heat  # noqa: E402
from camposcope.services.zones import area_ha, build_zones, synthetic_square_geojson  # noqa: E402
from camposcope.state import AppState  # noqa: E402
from test_cover_groups import _distance  # noqa: E402
from test_link import _Page  # noqa: E402


def _zones(size_ha):
    return {"features": [{"geometry": z.geojson}
                         for z in build_zones(synthetic_square_geojson(-12.5, -55.7, size_ha))]}


def test_a_small_property_has_no_cell_of_its_own_but_has_surroundings():
    inside, around = heat.areas(_zones(60))
    assert inside is None and area_ha(around) > 5000


def test_cells_on_the_boundary_belong_to_neither():
    zones = _zones(2000)
    inside, around = heat.areas(zones)
    home = shape(zones["features"][0]["geometry"])
    side = 2000 ** .5 * 100 - heat.CELL_M
    assert area_ha(inside) == pytest.approx(side ** 2 / 1e4, rel=0.01)
    assert not shape(around).intersects(home)
    assert heat.areas({}) == (None, None)


def test_the_last_year_is_a_full_one():
    assert heat.last_full_year(dt.date(2026, 12, 30)) == 2025
    assert heat.last_full_year(dt.date(2027, 1, 10)) == 2025
    assert heat.last_full_year(dt.date(2027, 2, 10)) == 2026


ROWS = [{"zone": "property", "year": 2003, "day": 32.0, "night": 18.0},
        {"zone": "around", "year": 2003, "day": 30.0, "night": 18.5},
        {"zone": "property", "year": 2005, "day": 33.0, "night": None},
        {"zone": "around", "year": 2005, "day": 32.0, "night": 19.0},
        {"zone": "around", "year": 2006, "day": 99.0, "night": 99.0}]


def test_the_difference_uses_only_the_years_both_have():
    assert heat.difference(ROWS, "day") == (1.5, 2003, 2005)
    assert heat.difference(ROWS, "night") == (-0.5, 2003, 2003)
    day, night = heat.headline(ROWS, "en")
    assert day["number"] == "+1.5 °C" and day["text"].startswith("Warmer")
    assert night["number"] == "−0.5 °C" and night["text"].startswith("Cooler")
    assert heat.headline(ROWS, "pt")[0]["number"] == "+1,5 °C"
    assert heat.headline([r for r in ROWS if r["zone"] == "around"], "pt") == []


def test_table_and_chart_leave_gaps_where_there_is_no_value():
    table = heat.table(ROWS, "en")
    assert [r["year"] for r in table] == ["2006", "2005", "2003"]
    assert table[1]["night_property"] == "—" and table[0]["day_property"] == "—"
    fig = heat_figure(ROWS, "en")
    assert len(fig.data) == 4 and list(fig.data[0].x) == [2003, 2004, 2005] and fig.data[0].y[1] is None
    assert _distance(DAY, NIGHT) >= 8


@pytest.mark.parametrize("state, clear", [(AppState, "_clear_property_results"),
                                          (CanadaState, "_clear_analysis_results")])
def test_another_property_forgets_it(state, clear):
    page = _Page(state, heat_rows=ROWS, heat_running=True, heat_failed=True, heat_provenance={"a": 1})
    assert not state.computed_vars["heat_too_small"].fget(page)
    getattr(page, clear)()
    assert not (page.heat_rows or page.heat_running or page.heat_failed or page.heat_provenance)
    page.heat_rows = ROWS[-1:]
    assert state.computed_vars["heat_too_small"].fget(page)


@pytest.mark.parametrize("state", [AppState, CanadaState])
@pytest.mark.parametrize("lang", ["pt", "en"])
def test_it_says_surface_and_not_air(state, lang):
    if state is AppState:
        from camposcope.translations import get_translations
    else:
        from camposcope.canada.translations import get_translations
    text = get_translations(lang)["heat_what"]
    assert ("superfície" in text and "Não é a temperatura do ar" in text) if lang == "pt" else (
        "surface" in text and "not air temperature" in text)
