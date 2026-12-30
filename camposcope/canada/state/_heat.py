"""The Canada page's words for ground heat; the request is ``camposcope/state/_heat.py``."""

from __future__ import annotations

from typing import Dict, List

import plotly.graph_objects as go
import reflex as rx

from ...components.heat_chart import heat_figure
from ...services import heat


class CanadaHeatViewMixin(rx.State, mixin=True):

    @rx.var(cache=True, deps=["heat_rows", "language"], auto_deps=False)
    def heat_headline(self) -> List[Dict[str, str]]:
        return heat.headline(self.heat_rows, self.language)

    @rx.var(cache=True, deps=["heat_rows", "language"], auto_deps=False)
    def heat_table(self) -> List[Dict[str, str]]:
        return heat.table(self.heat_rows, self.language)

    @rx.var(cache=True, deps=["heat_rows", "language"], auto_deps=False)
    def heat_chart(self) -> go.Figure:
        return heat_figure(self.heat_rows, self.language)
