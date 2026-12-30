"""The top of the land-cover tab, for both pages: the sentence before the chart.

``S`` is the page's state class; both carry the same names (``cover_sentence`` …) over their own
result rows, and ``services/cover_summary.py`` holds the rules.
"""

from __future__ import annotations

import reflex as rx


def sentence(S) -> rx.Component:
    return rx.cond(S.cover_sentence, rx.text(S.cover_sentence, size="3", weight="medium"))
