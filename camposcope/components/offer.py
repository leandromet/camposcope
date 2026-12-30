"""A small box over the map, for what the click found: other registrations, or no answer.

On a computer it stands over the map, where the click was; in the scrolled side panel nobody
saw it. The phone sheet keeps its own copy and scrolls to it.
"""

from __future__ import annotations

import reflex as rx

from .accessible import row_button


def offer_box(note, *children, accent: str, close_label, on_close, on_map: bool) -> rx.Component:
    place = dict(
        position="absolute", top="12px", left="50%", transform="translateX(-50%)",
        width="min(380px, calc(100% - 24px))", max_height="calc(100% - min(var(--cs-foot, 0px), 45vh) - 40px)",
        overflow_y="auto", z_index="996", padding="12px 14px",
        background="var(--color-panel-solid)", border=f"2px solid var(--{accent}-9)",
        border_radius="var(--radius-3)", box_shadow="0 4px 18px rgba(0,0,0,.35)",
        display=["none", "none", "block", "block"], class_name="cs-choose",
    ) if on_map else dict(
        width="100%", padding_y="8px", class_name="cs-choose-sheet",
        on_mount=rx.call_script(
            "document.querySelectorAll('.cs-choose-sheet').forEach(function(e){e.scrollIntoView({block:'nearest'})})"),
    )
    return rx.box(
        rx.vstack(
            rx.hstack(
                rx.text(note, size="2", weight="medium", flex="1"),
                rx.el.button(rx.icon("x", size=18, aria_hidden="true"), type="button", class_name="cs-plain",
                             on_click=on_close, aria_label=close_label, min_width="28px", min_height="28px"),
                align="start", spacing="2", width="100%",
            ),
            *children,
            spacing="2", width="100%",
        ),
        role="region", aria_live="polite", aria_label=note, **place,
    )


def offer_row(is_open, area_ha, detail, open_label, on_click, accent: str) -> rx.Component:
    """One of the options: the open one is marked, the others are buttons."""
    return rx.cond(
        is_open,
        rx.box(
            rx.text(f"{area_ha} ha", size="2", weight="bold", as_="span"),
            rx.text(" · ", open_label, size="2", as_="span"),
            padding="6px 8px", border_left=f"4px solid var(--{accent}-9)",
            background=f"var(--{accent}-3)", border_radius="var(--radius-2)", aria_current="true",
        ),
        row_button(
            rx.text(f"{area_ha} ha", size="2", weight="bold"),
            rx.text(detail, size="1", color="var(--gray-11)"),
            on_click=on_click,
        ),
    )
