"""Choosing one clear day, and what the map shows of it (services/clear_scene.py, state/_scenes.py)."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

from camposcope.canada.state import CanadaState  # noqa: E402
from camposcope.services import clear_scene as cs  # noqa: E402
from camposcope.services.zones import build_zones, synthetic_square_geojson  # noqa: E402
from camposcope.state import AppState  # noqa: E402
from test_link import _Page  # noqa: E402

YEAR = 2026
STATES = pytest.mark.parametrize("state", [AppState, CanadaState])


def _day(date, cloud=0.0, snow=0.0, shadow=0.0, seen=1.0, haze=0.02):
    return dict(date=date, cloud=cloud, snow=snow, shadow=shadow, seen=seen, haze=haze)


def test_a_cloudy_or_partial_day_is_never_called_clear():
    bad = [_day("2026-05-01", cloud=0.03), _day("2026-05-02", shadow=0.06), _day("2026-05-03", seen=0.9),
           _day("2026-05-04", haze=None), {"date": "2026-05-05"}]
    assert cs.clearest(bad, newest=True, this_year=YEAR) is None
    assert cs.clearest(bad + [_day("2024-05-06")], newest=True, this_year=YEAR)["date"] == "2024-05-06"
    assert cs.clearest([], newest=False, this_year=YEAR) is None


def test_among_clear_days_snow_and_haze_lose_and_age_decides():
    days = [_day("2025-01-10", snow=0.8), _day("2024-07-01"), _day("2026-07-01"), _day("2026-07-02", haze=0.09)]
    assert cs.clearest(days, newest=True, this_year=YEAR)["date"] == "2026-07-01"
    old = [_day("1989-07-01"), _day("1985-07-01"), _day("1984-07-01", cloud=0.02)]
    assert cs.clearest(old, newest=False, this_year=YEAR)["date"] == "1985-07-01"


@pytest.mark.parametrize("date, months", [("1985-01-15", [12, 1, 2]), ("1985-12-15", [11, 12, 1]),
                                          ("1985-06-15", [5, 6, 7])])
def test_the_season_is_the_month_and_its_neighbours(date, months):
    assert cs.season(date) == months


def _area():
    zones = build_zones(synthetic_square_geojson(-12.5, -55.7, 60))
    return {"features": [{"geometry": z.geojson} for z in zones]}


def test_the_area_is_the_property_and_its_first_ring():
    from camposcope.services.zones import area_ha

    area = cs.area_of(_area())
    side = 60 ** .5 * 100
    assert area_ha(area) == pytest.approx((side ** 2 + 4 * side * 500 + 3.14 * 500 ** 2) / 1e4, rel=0.01)
    assert cs.area_of({}) is None and cs.area_key(None) == ""


def test_find_falls_back_and_says_the_season_differs(monkeypatch):
    asked = []

    def days(family, first, last, region, size, months=None):
        asked.append((family, first, months))
        if family == "landsat":
            return [_day("1995-07-10")] if first == 1991 else [_day("1986-07-01", cloud=0.5)]
        return [] if months else [_day("2026-02-01")]

    monkeypatch.setattr(cs, "_days", days)
    monkeypatch.setattr(cs, "get_ee", lambda: None)
    monkeypatch.setattr("ee.Geometry", lambda g: g)
    cs._found.clear()
    found = cs.find(cs.area_of(_area()))
    assert found["old"]["date_pt"] == "10/07/1995" and found["new"]["date"] == "2026-02-01"
    assert found["same_season"] is False
    assert [a[1] for a in asked[:2]] == [1984, 1991] and asked[2][2] == [6, 7, 8] and asked[3][2] is None
    cs.find(cs.area_of(_area()))
    assert len(asked) == 4                                  # remembered
    cs._found.clear()


NEW = {"date": "2026-07-01", "satellite": "Sentinel-2"}
OLD = {"date": "1985-07-01", "satellite": "Landsat 5"}


@STATES
def test_what_was_asked_and_what_there_is(state):
    page = _Page(state, scene_new=NEW, scene_old=OLD)
    page._settle_scene("both")
    assert (page.scene_view, page.scene_note) == ("both", "")
    page.scene_old = {}
    page._settle_scene("both")
    assert (page.scene_view, page.scene_note) == ("new", "scene_no_pair")
    page.scene_new = {}
    page._settle_scene("new")
    assert (page.scene_view, page.scene_note) == ("", "scene_none")


@STATES
def test_the_scene_stands_in_the_place_of_the_analysis_layer(state):
    page = _Page(state, scene_specs={"old": {"id": "o", "url": "u"}, "new": {"id": "n", "url": "u"}},
                 active_analysis_layer_key="a", analysis_layer_specs={"a": {"id": "a", "url": "u"}},
                 swipe_layer_keys=[], show_car_layer=False, show_parcel_layer=False)
    layers = lambda: [(s["id"], s.get("clip")) for s in state.computed_vars["map_layers"].fget(page)[1:]]  # noqa: E731
    swipe = lambda: state.computed_vars["map_swipe_enabled"].fget(page)  # noqa: E731
    assert layers() == [("a", None)] and not swipe()
    page.scene_view = "both"
    assert layers() == [("swipe:o", "left"), ("swipe:n", "right")] and swipe()
    page.scene_view, page.swipe_layer_keys = "new", ["x", "y"]
    assert layers() == [("n", None)] and not swipe()


def test_another_property_forgets_the_scenes():
    page = _Page(AppState, scene_view="both", scene_new=NEW, scene_old=OLD, scene_running=True, _scene_area="k")
    page._clear_property_results()
    assert not (page.scene_view or page.scene_new or page.scene_old or page.scene_running or page._scene_area)
    page = _Page(CanadaState, scene_view="both", scene_new=NEW, scene_old=OLD, scene_running=True)
    page._clear_analysis_results()
    assert not (page.scene_view or page.scene_new or page.scene_old or page.scene_running)
