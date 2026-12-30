"""Application state.

``AppState`` is assembled from mixins, one per coherent slice
(doc/02-architecture.md §5) — the pattern Yvynation arrived at and Naturametrics
kept. Mixins are ``rx.State, mixin=True`` and own no state at class level.

**Rule:** never store ``ee.Geometry`` or ``ee.Image`` in a state var — they are
not serialisable (constraint C2). State holds GeoJSON dicts and plain values;
Earth Engine objects are rebuilt inside service functions.
"""

from __future__ import annotations

import reflex as rx

from ._analysis import (
    AnalysisMixin, BiomassMixin, FireMixin, ForestChangeMixin, SpotCoverageMixin,
    ValidacaoMixin,
)
from ._checklist import ChecklistMixin
from ._export import ExportMixin
from ._gbif import GbifMixin
from ._heat import HeatMixin, HeatViewMixin
from ._imovel import ImovelMixin
from ._landscape import LandscapeMixin
from ._layers import LayersMixin
from ._link import LinkMixin
from ._recover import RecoverMixin
from ._scenes import SceneMixin
from ._search import SearchMixin
from ._share_image import BrazilShareImageMixin, ShareImageMixin
from ._transitions import TransitionsMixin
from ._ui import UIMixin
from ._zones import ZonesMixin


class AppState(SearchMixin, ImovelMixin, ZonesMixin, LayersMixin, AnalysisMixin,
               ForestChangeMixin, BiomassMixin, FireMixin, SpotCoverageMixin,
               ValidacaoMixin, TransitionsMixin, LandscapeMixin, GbifMixin,
               ExportMixin, LinkMixin, SceneMixin, HeatMixin,
               HeatViewMixin, ChecklistMixin, RecoverMixin, ShareImageMixin, BrazilShareImageMixin, UIMixin, rx.State):
    """Root application state."""

    @rx.event
    def on_load(self):
        """Adopt ``?lang=``, then ``?car=`` or ``?lat=&lon=`` (see _link.py)."""
        self.adopt_lang_param()
        return self._open_link()


__all__ = ["AppState"]
