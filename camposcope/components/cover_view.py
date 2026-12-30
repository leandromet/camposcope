"""The top of the land-cover tab, for both pages: the sentence before the chart, and the
property against its surroundings.

``S`` is the page's state class; both carry the same names (``cover_sentence`` …) over their own
result rows, and ``services/cover_summary.py`` holds the rules.
"""

from __future__ import annotations

import reflex as rx

from .layout import MUTED, PROPERTY_COLOR


def sentence(S) -> rx.Component:
    return rx.cond(S.cover_sentence, rx.text(S.cover_sentence, size="3", weight="medium"))


def difference(S) -> rx.Component:
    """Its own number, not a second bar to compare by eye."""
    d = S.cover_difference
    return rx.cond(
        d.contains("number"),
        rx.flex(
            rx.hstack(
                rx.text(d["number"], size="6", weight="bold", white_space="nowrap"),
                rx.text(d["unit"], size="1", color=MUTED),
                spacing="2", align="baseline",
            ),
            rx.vstack(
                rx.text(d["text"], size="2"),
                rx.cond(d["before"], rx.text(d["before"], size="1", color=MUTED)),
                spacing="0",
            ),
            direction=rx.breakpoints(initial="column", md="row"), gap="4px 16px", align_items=["start", "start", "center"],
            border_left=f"3px solid {PROPERTY_COLOR}", padding_left="10px",
        ),
    )


def detail_switch(S) -> rx.Component:
    """About eight groups, or the official classes. Same total either way."""
    return rx.segmented_control.root(
        rx.segmented_control.item(S.tr["cover_simple"], value="simple"),
        rx.segmented_control.item(S.tr["cover_full"], value="full"),
        value=rx.cond(S.cover_simple, "simple", "full"),
        on_change=S.set_cover_detail, size="1", aria_label=S.tr["cover_detail"],
    )
