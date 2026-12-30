"""The Canada page's share image: ``camposcope/services/share_image.py`` with the crop inventory."""

from __future__ import annotations

from ...services.share_image import Page
from ..config import aafc
from ..config.cover_groups import ACI_SCHEME
from .aci_history import aci_year_image

CANADA = Page(
    scheme=ACI_SCHEME, codes=tuple(sorted(aafc.ACI_LABELS_EN)), image=aci_year_image,
    source={"en": "Annual Crop Inventory, Agriculture and Agri-Food Canada",
            "pt": "Annual Crop Inventory, Agriculture and Agri-Food Canada"},
    boundary={"en": "Boundary from ParcelMap BC; not a legal survey.",
              "pt": "Limite do ParcelMap BC; não é um levantamento legal."},
    accent="#1f7a5c")
