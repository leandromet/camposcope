"""The card "what to check in the record" and its one-page sheet (services/checklist.py, sheet.py)."""

from __future__ import annotations

import asyncio
import logging
from typing import Dict, List

import reflex as rx

from ..services import checklist as svc
from ..services import sheet
from ._proxy import plain

logger = logging.getLogger(__name__)


class ChecklistMixin(rx.State, mixin=True):
    sheet_busy: bool = False
    sheet_failed: bool = False

    def _points(self) -> List[Dict[str, str]]:
        return svc.checklist(
            plain(self.imovel), declared_ha=self.area_declarada_ha, computed_ha=self.area_calculada_ha,
            overlaps=plain(self.overlaps), overlaps_checked=self.overlaps_checked,
            overlaps_error=self.overlaps_error, lang=self.lang)

    # Explicit deps: the fields live on sibling mixins, which the automatic scan cannot see.
    @rx.var(cache=True, auto_deps=False, deps=[
        "imovel", "area_declarada_ha", "area_calculada_ha", "overlaps", "overlaps_checked",
        "overlaps_error", "lang"])
    def checklist(self) -> List[Dict[str, str]]:
        return self._points()

    @rx.var(cache=True, auto_deps=False, deps=["lang"])
    def ck(self) -> Dict[str, str]:
        """The card's words."""
        return svc.words(self.lang)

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
