"""The simple view of the Annual Crop Inventory: the eight groups the Validation tab already uses
(``vlce2.py``), in the colours shared with the Brazil page."""

from __future__ import annotations

from ...config.cover_groups import Scheme
from . import vlce2

#: The Validation tab's group -> the colour set's name for it.
_NAMES = {"forest": "forest", "wetland": "wetland", "shrub_herb": "open", "cropland": "crops",
          "water": "water", "barren": "bare", "urban": "urban", "other": "no_data"}

ACI_SCHEME = Scheme(
    order=tuple(_NAMES[g] for g in vlce2.GROUP_ORDER),
    labels={"pt": {_NAMES[g]: t for g, t in vlce2.GROUP_LABELS_PT.items()},
            "en": {_NAMES[g]: t for g, t in vlce2.GROUP_LABELS_EN.items()}},
    group_of=lambda code: _NAMES[vlce2.aci_group(code)],
)
