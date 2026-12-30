"""The address of the Canada page: the counterpart of ``camposcope/state/_link.py``, whose rules
apply here with ``pid`` in the place of ``car``.

A protected area and the 500 ha square have no parcel identifier, so their link is the place that
was clicked. It opens with a marker, and the reader's click brings the area back.
"""

from __future__ import annotations

from typing import Any, Dict, List

import reflex as rx

from ...components.place_link import parse_place, set_url_script
from ...state._link import LINK_ZOOM, rounded
from ..config import pmbc as vocab
from ..services import bc_lookup


def parcel_identifier(value: str) -> str:
    """The identifier in a link as the parcel card shows it, or ``""`` when it has no such shape."""
    try:
        return vocab.format_pid(vocab.parse_pid(value))
    except vocab.PidError:
        pass
    try:
        return f"PF-{vocab.parse_fabric_id(value)}"
    except vocab.PidError:
        return ""


class CanadaLinkMixin(rx.State, mixin=True):
    """The address, both ways."""

    #: ``[lat, lon]`` a link opened the page at, while no area has been chosen.
    link_place: List[float] = []

    def _address_point(self) -> List[float]:
        """A parcel's centroid; for an area without identifier, the point that was clicked."""
        if not self.parcel:
            return list(self.link_place)
        source = "centroid" if self.parcel["kind"] == "parcel" else "click"
        return rounded(self.parcel[f"{source}_lat"], self.parcel[f"{source}_lon"])

    def _address(self) -> Dict[str, Any]:
        """What the address should say now; empty when there is nothing to share."""
        point = self._address_point()
        if len(point) != 2:
            return {}
        params: Dict[str, Any] = {"lat": point[0], "lon": point[1], "lang": self.language}
        if self.parcel.get("kind") == "parcel":
            params["pid"] = self.parcel["identifier"]
        return params

    def write_address(self):
        """Put the selection in the address bar, without reloading anything."""
        params = self._address()
        if params:
            return rx.call_script(set_url_script(params))

    @rx.event
    def clear_property(self):
        """The way back to the empty map (see the Brazil page)."""
        self._forget_parcel()
        self.link_place = []
        return [self.__class__.clear_search,
                rx.call_script(set_url_script({"lang": self.language}))]

    def _open_link(self):
        """Read ``pid``, ``lat`` and ``lon``, inside ``on_load`` itself (see the Brazil page)."""
        query = self.router.url.query_parameters
        identifier = parcel_identifier(query.get("pid", ""))
        place = parse_place(query.get("lat"), query.get("lon"))
        if place and bc_lookup.classify(*place) not in ("bc", "canada"):
            place = None
        self.link_opened = bool(identifier or place)

        if identifier:
            self.link_place = []
            if self.parcel.get("identifier") == identifier:
                return self._resume()
            self.query = identifier
            return self.__class__.load_by_identifier(identifier)
        if place:
            point = rounded(*place)
            if (self.parcel and self.parcel["kind"] != "parcel"
                    and self._address_point() == point):
                return self._resume()
            self._forget_parcel()
            self.link_place = point
            self.search_pin = point
            self.fit_bounds = []
            self.center = point
            self.zoom = LINK_ZOOM
            return None
        self.link_place = []
        return self.__class__.write_address if self.parcel else None

    def _resume(self):
        """The linked area is the one already selected: keep its results, ask nobody again."""
        events = [self.__class__.write_address]
        if not self.history_rows and not self.history_running:
            events.append(self.__class__.run_aci_history)
        return events

    def _forget_parcel(self) -> None:
        """Back to no selection, so a link to a place does not open on somebody's parcel."""
        self.parcel = {}
        self.parcel_geojson = {}
        self.candidates = []
        self.parcel_error = ""
        self._clear_analysis_results()
        self.history_error = ""
        self.history_rows = []
        self.history_degraded = False
        self.history_notes = []
        self.history_provenance = {}
        self.active_analysis_layer_key = ""
        self.swipe_layer_keys = []
        self.build_zones()
