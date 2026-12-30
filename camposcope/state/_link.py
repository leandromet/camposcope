"""The address of the page: read on load, written when a property is chosen.

Names and format are the suite's (``components/place_link.py``). What this page adds:

* ``car`` wins over ``lat``/``lon``. The coordinates beside it are the property's centroid, there so
  that the links to the other platforms can carry the place without the code.
* ``lat``/``lon`` alone mark a place and select nothing. The cadastre is not queried from a link:
  it is a public service with limits, and whose land it is stays a question the reader asks by
  clicking. The 500 ha square has no code, so its link is a place too.
* A value that cannot be used (a malformed code, a place outside Brazil) is ignored, and the page
  loads as it does without it.
"""

from __future__ import annotations

from typing import Any, Dict, List

import reflex as rx

from ..components.place_link import parse_place, set_url_script
from ..config import sicar as vocab
from ..services.uf_lookup import uf_for_point

#: Close enough for the property outlines to show around the marker.
LINK_ZOOM = 14


def rounded(lat: float, lon: float) -> List[float]:
    """A point with the decimals an address carries, so the two can be compared."""
    return [round(float(lat), 5), round(float(lon), 5)]


class LinkMixin(rx.State, mixin=True):
    """The address, both ways."""

    #: ``[lat, lon]`` the address carries for the selected area: a property's centroid, or the
    #: centre of the 500 ha square. Empty while nothing is selected.
    address_point: List[float] = []
    #: ``[lat, lon]`` a link opened the page at, while no property has been chosen.
    link_place: List[float] = []

    def _address(self) -> Dict[str, Any]:
        """What the address should say now; empty when there is nothing to share."""
        point = self.address_point if self.imovel else self.link_place
        code = self.imovel.get("cod_imovel", "")
        if not (code or len(point) == 2):
            return {}
        params: Dict[str, Any] = {"car": code, "lang": self.lang}
        if len(point) == 2:
            params["lat"], params["lon"] = point
        return params

    @rx.event
    def write_address(self):
        """Put the selection in the address bar. ``replaceState`` reloads nothing, so this never
        runs ``on_load`` or an analysis again."""
        params = self._address()
        if params:
            return rx.call_script(set_url_script(params))

    @rx.event
    def clear_property(self):
        """The way back to the empty map. The address goes too, or a reload would bring the property
        back; the map stays where it is (constraint C1)."""
        self._forget_property()
        self.link_place = []
        self.code_input = ""
        return [self.__class__.clear_search, rx.call_script(set_url_script({"lang": self.lang}))]

    def _open_link(self):
        """Read ``car``, ``lat`` and ``lon``. Runs inside ``on_load`` itself, before the page counts
        as hydrated, so that the quick-start card never flashes over a linked property."""
        query = self.router.url.query_parameters
        try:
            code = vocab.normalise_cod_imovel(query.get("car", ""))
        except ValueError:
            code = ""
        place = parse_place(query.get("lat"), query.get("lon"))
        uf = uf_for_point(*place) if place else None
        self.link_opened = bool(code or uf)

        if code:
            self.link_place = []
            if self.imovel.get("cod_imovel", "") == code:
                return self._resume()       # a reload: the property is still here
            self.code_input = code
            return self.__class__.search_by_code
        if place and uf:
            point = rounded(*place)
            if self.imovel and not self.imovel.get("cod_imovel") and self.address_point == point:
                return self._resume()       # a reload of the 500 ha square
            self._forget_property()
            self.link_place = point
            self.search_pin = point
            self.search_uf = uf             # which state's outlines the map draws
            self.fit_bounds = []
            self.center = point
            self.zoom = LINK_ZOOM
            return None
        # A bare address while a property is still selected (back from the Canada page, say).
        self.link_place = []
        return self.__class__.write_address if self.imovel else None

    def _resume(self):
        """The linked area is the one already selected: keep its results, ask nobody again."""
        events = [self.__class__.write_address]
        if not self.history_rows and not self.history_running:
            events.append(self.__class__.run_history)
        if self.imovel.get("cod_imovel") and not self.overlaps_checked:     # a drawn square has no code
            events.append(self.__class__.load_overlaps)
        return events

    def _forget_property(self) -> None:
        """Back to no selection, so a link to a place does not open on somebody's property."""
        self.imovel = {}
        self.imovel_geojson = {}
        self.address_point = []
        self.candidates = []
        self.sicar_error = ""
        self._clear_property_results()
        self.history_error = ""
        self.history_rows = []
        self.history_degraded = False
        self.history_notes = []
        self.history_provenance = {}
        self.active_analysis_layer_key = ""
        self.swipe_layer_keys = []
        self.build_zones()
