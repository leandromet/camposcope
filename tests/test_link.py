"""The address of a result: read on load, written on selection (state/_link.py, both pages)."""

from __future__ import annotations

from types import SimpleNamespace
from urllib.parse import parse_qsl

import pytest

from camposcope.canada.state import CanadaState
from camposcope.canada.state._link import parcel_identifier
from camposcope.canada.state._parcel import CanadaParcelMixin
from camposcope.components.share import WARNING
from camposcope.services import zones
from camposcope.services.demonstracao import EXEMPLO_PADRAO as CAR
from camposcope.state import AppState

IN_BRAZIL = "lat=-12.5&lon=-55.7"
IN_CANADA = "lat=49.88&lon=-119.49"
PID = "003-269-451"


class _Page:
    """A state's fields and methods without a Reflex session: enough for the plain handlers."""

    def __init__(self, state, query="", **fields):
        self._state = state
        self.router = SimpleNamespace(url=SimpleNamespace(query_parameters=dict(parse_qsl(query))))
        for name, field in state.get_fields().items():
            if name not in ("router", "tr"):
                try:
                    self.__dict__[name] = field.default_value()
                except Exception:  # noqa: BLE001 - framework fields this double does not need
                    continue
        self.__dict__.update(fields)

    @property
    def __class__(self):            # handlers chain others through self.__class__, as with a proxy
        return self._state

    def __getattr__(self, name):
        handler = self._state.event_handlers.get(name)
        fn = handler.fn if handler else None
        if fn is None:
            fn = next((vars(c)[name] for c in self._state.__mro__ if name in vars(c)), None)
        if fn is None:
            raise AttributeError(name)
        return fn.__get__(self) if hasattr(fn, "__get__") else fn


def _names(events):
    """The handlers an event list chains to."""
    if events is None:
        return []
    out = []
    for e in events if isinstance(events, list) else [events]:
        handler = getattr(e, "handler", e)
        out.append(handler.fn.__name__)
    return out


def _brazil(query="", **fields):
    page = _Page(AppState, query, **fields)
    return page, _names(page._open_link())


def _canada(query="", **fields):
    page = _Page(CanadaState, query, **fields)
    return page, _names(page._open_link())


# --- reading ----------------------------------------------------------------
def test_car_wins_over_the_place():
    page, events = _brazil(f"car={CAR.lower()}&{IN_BRAZIL}")
    assert events == ["search_by_code"] and page.code_input == CAR
    assert page.link_opened and not page.link_place and not page.search_pin


def test_a_place_centres_and_marks_without_asking_the_cadastre():
    page, events = _brazil(IN_BRAZIL)
    assert events == []
    assert page.center == page.search_pin == page.link_place == [-12.5, -55.7]
    assert page.zoom == 14 and page.search_uf == "MT" and page.link_opened


@pytest.mark.parametrize("query", ["", "car=", "car=abc", "lat=x&lon=1", "lat=nan&lon=1", "lat=-12.5",
                                   "lat=95&lon=-55", IN_CANADA, f"car=abc&{IN_CANADA}"])
def test_what_cannot_be_used_leaves_the_page_as_it_loads(query):
    page, events = _brazil(query)
    fresh, _ = _brazil()
    assert events == [] and not page.link_opened
    for name in ("center", "zoom", "fit_bounds", "search_pin", "code_input", "sicar_error"):
        assert getattr(page, name) == getattr(fresh, name), name


def test_a_malformed_code_beside_a_good_place_still_opens_the_place():
    page, events = _brazil(f"car=abc&{IN_BRAZIL}")
    assert events == [] and page.link_place


def test_reload_keeps_the_property_and_its_results():
    held = {"imovel": {"kind": "imovel", "cod_imovel": CAR}, "address_point": [-12.5, -55.7]}
    _, events = _brazil(f"car={CAR}", history_rows=[{"a": 1}], overlaps_checked=True, **held)
    assert events == ["write_address"]
    _, events = _brazil(f"car={CAR}", overlaps_checked=True, **held)
    assert events == ["write_address", "run_history"]
    # The neighbours are asked for again when the last answer never came.
    _, events = _brazil(f"car={CAR}", history_rows=[{"a": 1}], overlaps_checked=False, **held)
    assert events == ["write_address", "load_overlaps"]


def test_a_place_does_not_open_on_the_previous_property():
    page, events = _brazil(IN_BRAZIL, imovel={"kind": "imovel", "cod_imovel": CAR},
                           address_point=[-1.0, -50.0], history_rows=[{"a": 1}])
    assert events == [] and not page.imovel and not page.history_rows and not page.address_point


def test_reload_of_the_square_keeps_it():
    page, events = _brazil(IN_BRAZIL, imovel={"kind": "square", "cod_imovel": ""},
                           address_point=[-12.5, -55.7], history_rows=[{"a": 1}])
    assert events == ["write_address"] and page.imovel


def test_canada_reads_pid_then_place():
    page, events = _canada(f"pid=003269451&{IN_CANADA}")
    assert events == ["load_by_identifier"] and page.query == PID and not page.link_place
    page, events = _canada(IN_CANADA)
    assert events == [] and page.search_pin == [49.88, -119.49] and page.fit_bounds == []
    assert page.link_opened


@pytest.mark.parametrize("query", ["", "pid=abc", IN_BRAZIL, "lat=&lon="])
def test_canada_ignores_what_it_cannot_use(query):
    page, events = _canada(query)
    fresh, _ = _canada()
    assert events == [] and not page.link_opened and not page.search_pin
    assert page.fit_bounds == fresh.fit_bounds and page.center == fresh.center


def test_identifiers_are_read_as_the_card_shows_them():
    assert parcel_identifier("003269451") == parcel_identifier(PID) == PID
    assert parcel_identifier("pf-1501666") == "PF-1501666"
    assert parcel_identifier("x") == parcel_identifier("") == ""


def test_a_new_place_forgets_the_parcel():
    parcel = CanadaParcelMixin._base_dict("parcel", PID, 1.0, "")
    page, events = _canada(IN_CANADA, parcel=parcel, history_rows=[{"a": 1}])
    assert events == [] and not page.parcel and not page.history_rows


# --- writing ----------------------------------------------------------------
def test_brazil_address():
    page = _Page(AppState)
    assert page._address() == {}
    page = _Page(AppState, imovel={"cod_imovel": CAR}, address_point=[-12.5, -55.7], lang="en")
    assert page._address() == {"car": CAR, "lat": -12.5, "lon": -55.7, "lang": "en"}
    page = _Page(AppState, imovel={"cod_imovel": ""}, address_point=[-12.5, -55.7])
    assert page._address() == {"car": "", "lat": -12.5, "lon": -55.7, "lang": "pt"}


def test_canada_address_names_only_parcels():
    base = CanadaParcelMixin._base_dict("parcel", PID, 1.0, "")
    base.update(centroid_lat=49.88, centroid_lon=-119.49, click_lat=49.881, click_lon=-119.491)
    page = _Page(CanadaState, parcel=base)
    assert page._address() == {"pid": PID, "lat": 49.88, "lon": -119.49, "lang": "en"}
    for kind in ("park", "square"):
        page = _Page(CanadaState, parcel={**base, "kind": kind, "identifier": "a name"})
        assert page._address() == {"lat": 49.881, "lon": -119.491, "lang": "en"}


def test_every_selection_writes_the_address():
    import inspect

    from camposcope.canada.state import _parcel
    from camposcope.state import _imovel
    for module, adoptions in ((_imovel, 3), (_parcel, 5)):
        assert inspect.getsource(module).count("self.__class__.write_address") == adoptions


def test_centroid_has_five_decimals():
    square = zones.synthetic_square_geojson(-12.5, -55.7, area_ha=500.0)
    lat, lon = zones.centroid(square)
    assert abs(lat + 12.5) < 1e-3 and abs(lon + 55.7) < 1e-3 and lat == round(lat, 5)
    assert zones.centroid({}) == []


# --- on the page ------------------------------------------------------------
def test_the_card_stays_closed_on_a_link_and_the_help_brings_it_back():
    for state in (AppState, CanadaState):
        page = _Page(state, quickstart_seen="", link_opened=True)
        shown = state.computed_vars["show_quickstart"].fget
        assert not shown(page)
        page.reset_quickstart()
        assert shown(page)


def test_warning_and_hint_exist_in_every_language():
    from camposcope.canada.translations import TRANSLATIONS as ca
    from camposcope.translations import TRANSLATIONS as br
    assert set(WARNING) == {"en", "pt", "es", "fr"}
    assert all(t["link_place_hint"] and t["address_notice"] for t in (*br.values(), *ca.values()))


def test_both_pages_mount_the_place_script_and_one_button():
    from camposcope.canada.pages.index import canada_index
    from camposcope.pages.index import index
    for page in (index, canada_index):
        text = str(page())
        assert "__umaPlace" in text and "data-uma-copy" in text


# --- clearing ---------------------------------------------------------------
def test_clear_empties_the_selection_and_the_address():
    page = _Page(AppState, imovel={"kind": "imovel", "cod_imovel": CAR}, code_input=CAR,
                 address_point=[-12.5, -55.7], history_rows=[{"a": 1}], hansen_has_run=True)
    events = page.clear_property()
    assert not page.imovel and not page.history_rows and not page.hansen_has_run
    assert not page.code_input and not page._address()
    assert events[0].fn.__name__ == "clear_search"
    script = str(events[1])
    assert CAR not in script and all(k in script for k in ("car", "lat", "lon"))

    page = _Page(CanadaState, parcel={"kind": "parcel", "identifier": PID}, history_rows=[{"a": 1}])
    page.clear_property()
    assert not page.parcel and not page.history_rows and not page._address()
