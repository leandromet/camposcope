"""The share image and the map image: the request, for both pages (services/share_image.py)."""

from __future__ import annotations

import asyncio
import logging

import reflex as rx

from ..services import share_image
from ..services.uf_lookup import uf_for_point
from ._proxy import plain

logger = logging.getLogger(__name__)


class ShareImageMixin(rx.State, mixin=True):
    """Each page gives ``_share_image_request`` and ``_share_image_page``."""

    #: "" or the kind being made.
    share_image_busy: str = ""
    share_image_failed: bool = False
    #: The reader's choice to name the property. Off, and off again for every new property.
    share_image_named: bool = False

    @rx.event
    def set_share_image_named(self, value: bool) -> None:
        self.share_image_named = value

    @rx.event(background=True)
    async def make_share_image(self, kind: str):
        if kind not in share_image.KINDS:
            return
        async with self:
            if self.share_image_busy or not self.history_rows or self.history_running:
                return
            self.share_image_busy, self.share_image_failed = kind, False
            area = plain(self.zones_geojson)
            try:
                page, req = self._share_image_page(), self._share_image_request()
            except Exception as exc:                   # noqa: BLE001
                logger.warning("Share image: no request: %s", type(exc).__name__)
                self.share_image_busy, self.share_image_failed = "", True
                return
        try:
            data, name = await asyncio.get_running_loop().run_in_executor(
                None, share_image.build, page, req, kind)
        except Exception as exc:                       # noqa: BLE001
            logger.warning("Share image %s failed: %s", kind, type(exc).__name__)
            data, name = b"", ""
        async with self:
            if plain(self.zones_geojson) != area:
                return                     # another property meanwhile; choosing it reset all this
            self.share_image_busy, self.share_image_failed = "", not data
        if data:
            return rx.download(data=data, filename=name, mime_type="image/png")


class BrazilShareImageMixin(rx.State, mixin=True):
    def _share_image_page(self):
        return share_image.BRAZIL

    def _share_image_request(self) -> share_image.ShareRequest:
        imovel, (lat, lon) = plain(self.imovel), self.address_point
        rural = imovel.get("kind") == "imovel"
        uf = imovel.get("uf") or uf_for_point(lat, lon)
        country = "Brasil" if self.lang == "pt" else "Brazil"
        req = share_image.anonymous(
            share_image.BRAZIL, kind="rural" if rural else "square", lat=lat, lon=lon, lang=self.lang,
            where=" · ".join((", ".join(p for p in (imovel.get("municipio"), uf) if p), country)),
            history_rows=plain(self.history_rows), zones=plain(self.zones), cover_kind=imovel.get("kind", ""))
        if rural and self.share_image_named:
            req = share_image.identified(req, code=imovel["cod_imovel"], address=self._address(),
                                         path="/", outline=plain(self.imovel_geojson))
        return req
