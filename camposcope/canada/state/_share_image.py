"""What the Canada page puts in its share image (see ``camposcope/state/_share_image.py``)."""

from __future__ import annotations

import reflex as rx

from ...services import share_image
from ...state._proxy import plain
from ..services import bc_lookup
from ..services.share_image import CANADA


class CanadaShareImageMixin(rx.State, mixin=True):
    def _share_image_page(self):
        return CANADA

    def _share_image_request(self) -> share_image.ShareRequest:
        """The province only: a municipality of a few parcels would say much more here. A park is
        not named either, and only a parcel can be."""
        parcel, pt = plain(self.parcel), self.language == "pt"
        lat, lon = parcel["centroid_lat"], parcel["centroid_lon"]
        kind = {"parcel": "rural", "park": "park"}.get(parcel["kind"], "square")
        province = (["Colúmbia Britânica" if pt else "British Columbia"]
                    if bc_lookup.classify(lat, lon) == "bc" else [])
        req = share_image.anonymous(
            CANADA, kind=kind, where=" · ".join([*province, "Canadá" if pt else "Canada"]),
            lat=lat, lon=lon, lang=self.language, history_rows=plain(self.history_rows),
            zones=plain(self.zones), cover_kind=parcel["kind"])
        if kind == "rural" and self.share_image_named:
            req = share_image.identified(req, code=parcel["identifier"], address=self._address(),
                                         path="/canada", outline=plain(self.parcel_geojson))
        return req
