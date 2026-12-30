"""Ground heat by day and night (services/heat.py), on request, for both pages."""

from __future__ import annotations

import asyncio
import logging
from typing import Any, Dict, List

import plotly.graph_objects as go
import reflex as rx

from ..components.heat_chart import heat_figure
from ..services import heat
from ._proxy import plain

logger = logging.getLogger(__name__)


class HeatMixin(rx.State, mixin=True):
    """The request and its rows, whichever the page."""

    heat_running: bool = False
    heat_failed: bool = False
    heat_rows: List[Dict[str, Any]] = []
    heat_provenance: Dict[str, Any] = {}

    @rx.var(cache=True, deps=["heat_rows"], auto_deps=False)
    def heat_too_small(self) -> bool:
        """The surroundings have values and the property none: no 1 km cell fits inside it."""
        return bool(self.heat_rows) and not any(r["zone"] == "property" for r in self.heat_rows)

    @rx.event(background=True)
    async def run_heat(self):
        async with self:
            if self.heat_running:
                return
            zones = plain(self.zones_geojson) or {}
            if not zones.get("features"):
                return
            self.heat_running, self.heat_failed = True, False
        rows, prov = [], {}
        try:
            rows, record = await asyncio.get_running_loop().run_in_executor(None, heat.ground_heat, zones)
            prov = record.to_dict()
        except Exception as exc:                       # noqa: BLE001
            logger.warning("Ground heat failed: %s", exc)
        async with self:
            if plain(self.zones_geojson) != zones:
                return                     # another property meanwhile; choosing it reset all this
            self.heat_running, self.heat_failed = False, not rows
            self.heat_rows, self.heat_provenance = rows, prov


class HeatViewMixin(rx.State, mixin=True):
    """The Brazil page's words for it; the Canada page has its own, its language var being another."""

    @rx.var(cache=True, deps=["heat_rows", "lang"], auto_deps=False)
    def heat_headline(self) -> List[Dict[str, str]]:
        return heat.headline(self.heat_rows, self.lang)

    @rx.var(cache=True, deps=["heat_rows", "lang"], auto_deps=False)
    def heat_table(self) -> List[Dict[str, str]]:
        return heat.table(self.heat_rows, self.lang)

    @rx.var(cache=True, deps=["heat_rows", "lang"], auto_deps=False)
    def heat_chart(self) -> go.Figure:
        return heat_figure(self.heat_rows, self.lang)
