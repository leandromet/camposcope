"""The card "what to check in the record" and its one-page sheet (services/checklist.py, sheet.py)."""

from __future__ import annotations

import asyncio
import logging
from typing import Any, Dict, List

import reflex as rx

from ..config.settings import DEFAULT_BASEMAP
from ..services import checklist as svc
from ..services import layers, sheet, spot
from ._proxy import plain

logger = logging.getLogger(__name__)


class ChecklistMixin(rx.State, mixin=True):
    sheet_busy: bool = False
    sheet_failed: bool = False
    #: The dates of the 2008 images over the property (services/spot.py), once asked for.
    land_2008: Dict[str, Any] = {}
    land_2008_busy: bool = False
    land_2008_failed: bool = False
    _layer_before_2008: bool = False

    def _points(self) -> List[Dict[str, str]]:
        return svc.checklist(
            plain(self.imovel), declared_ha=self.area_declarada_ha, computed_ha=self.area_calculada_ha,
            local_ha=self.area_local_ha,
            overlaps=plain(self.overlaps), overlaps_checked=self.overlaps_checked,
            overlaps_error=self.overlaps_error, lang=self.lang)

    # Explicit deps: the fields live on sibling mixins, which the automatic scan cannot see.
    @rx.var(cache=True, auto_deps=False, deps=[
        "imovel", "area_declarada_ha", "area_calculada_ha", "area_local_ha", "overlaps", "overlaps_checked",
        "overlaps_error", "lang"])
    def checklist(self) -> List[Dict[str, str]]:
        return self._points()

    @rx.var(cache=True, auto_deps=False, deps=["lang"])
    def ck(self) -> Dict[str, str]:
        """The card's words."""
        return svc.words(self.lang)

    @rx.var(cache=True, auto_deps=False, deps=["land_2008", "lang"])
    def land_2008_text(self) -> str:
        return svc.land_2008(plain(self.land_2008), self.lang) if self.land_2008 else ""

    @rx.var(cache=True, auto_deps=False, deps=["land_2008", "basemap"])
    def land_2008_shown(self) -> bool:
        return bool(self.land_2008.get("has_coverage")) and self.basemap.startswith("spot")

    @rx.event(background=True)
    async def show_2008(self):
        """The 2008 image under the outline, with its dates. The class layer would cover it, so it
        steps aside and comes back with today's map."""
        async with self:
            if self.land_2008_busy or self.imovel.get("kind") != "imovel":
                return
            self.land_2008_busy, self.land_2008_failed = True, False
            code, outline = self.imovel["cod_imovel"], plain(self.imovel_geojson)
        try:
            summary, _ = await asyncio.to_thread(spot.coverage, outline)
            spec = (await asyncio.to_thread(layers.ee_basemap_spec, "spot_2008_visual")
                    if summary["has_coverage"] else None)
            if summary["has_coverage"] and not spec:
                summary = {}                # dates without their picture help nobody
        except Exception as exc:                       # noqa: BLE001
            logger.warning("2008 image: no dates: %s", type(exc).__name__)
            summary, spec = {}, None
        async with self:
            if self.imovel.get("cod_imovel", "") != code:
                return                      # another property meanwhile; choosing it reset all this
            self.land_2008_busy, self.land_2008_failed = False, not summary
            self.land_2008 = summary
            if not summary.get("has_coverage"):
                return
            self.ee_basemap_urls["spot_2008_visual"] = spec["url"]
            if self.analysis_layer_enabled:
                self._layer_before_2008, self.analysis_layer_enabled = True, False
        return self.__class__.set_basemap("spot_2008_visual")

    @rx.event
    def hide_2008(self):
        events = [self.__class__.set_basemap(DEFAULT_BASEMAP)]
        if self._layer_before_2008 and not self.analysis_layer_enabled:
            events.append(self.__class__.toggle_analysis_layer)
        self._layer_before_2008 = False
        return events

    @rx.event(background=True)
    async def make_sheet(self):
        async with self:
            if self.sheet_busy or self.imovel.get("kind") != "imovel":
                return
            self.sheet_busy, self.sheet_failed = True, False
            code = self.imovel["cod_imovel"]
            request = sheet.SheetRequest(
                imovel=plain(self.imovel), points=self._points(), outline=plain(self.imovel_geojson),
                overlapped=self.overlaps_checked and bool(svc.real_overlaps(self.overlaps)),
                address=self._address(), lang=self.lang)
        try:
            data = await asyncio.to_thread(sheet.build, request)
        except Exception:                              # noqa: BLE001
            logger.exception("record sheet failed")
            data = b""
        async with self:
            if self.imovel.get("cod_imovel", "") != code:
                return                      # another property meanwhile; choosing it reset all this
            self.sheet_busy, self.sheet_failed = False, not data
        if data:
            return rx.download(data=data, filename=sheet.filename(request), mime_type="application/pdf")
