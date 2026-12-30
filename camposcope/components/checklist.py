"""The card "what to check in the record", first thing a landholder reads after choosing a property.

Constraint C4: no traffic light. What a point asks for is a word, and the same dark ink says all of
them. Text sizes are set here, not taken from the panel's tokens: this card is for reading.
"""

from __future__ import annotations

import reflex as rx

from ..config.settings import SPOT_ENABLED
from ..services.checklist import HOW, LOOK
from ..state import AppState
from .layout import ACCENT, BORDER, MUTED

_BODY = {"fontSize": "14px", "lineHeight": "1.5"}


def _tag(point) -> rx.Component:
    look = point["state"] == LOOK
    return rx.el.span(
        point["tag"],
        style={"fontSize": "12px", "lineHeight": "1.4", "padding": "1px 8px", "borderRadius": "999px",
               "whiteSpace": "nowrap", "border": "1px solid var(--gray-9)"},
        color=rx.cond(look, "var(--gray-1)", "var(--gray-12)"),
        background=rx.cond(look, "var(--gray-12)", "transparent"),
    )


def _point(point) -> rx.Component:
    return rx.el.li(
        rx.flex(rx.el.h3(point["title"], style={"fontSize": "14px", "fontWeight": "700", "margin": "0"}),
                _tag(point), gap="8px", align="center", wrap="wrap"),
        rx.el.p(point["text"], style={**_BODY, "margin": "2px 0 0"}),
        rx.cond(point["action"] != "",
                rx.el.p(point["action"], style={**_BODY, "margin": "2px 0 0"}, color=MUTED)),
        rx.cond(
            point["state"] == "unknown",
            rx.button(AppState.ck["retry"], on_click=AppState.load_overlaps, size="2", variant="soft",
                      margin_top="6px"),
        ),
        style={"padding": "10px 0", "borderTop": BORDER, "listStyle": "none"},
    )


def _step(key: str, label: str, href: str) -> rx.Component:
    return rx.el.li(
        AppState.ck[key], " ",
        rx.el.a(AppState.ck[label], rx.el.span(f" ({AppState.ck['new_tab']})", class_name="cs-sr-only"),
                href=href, target="_blank", rel="noopener noreferrer",
                style={"color": f"var(--{ACCENT}-12)", "textDecoration": "underline", "fontWeight": "600",
                       "display": "inline-block", "padding": "3px 0"}),
        style={**_BODY, "marginBottom": "6px"},
    )


def _land_2008() -> rx.Component:
    """The 2008 image, for whoever wants it: the law's date, the dates of the pictures, one button."""
    return rx.cond(
        SPOT_ENABLED,
        rx.box(
            rx.el.h3(AppState.ck["y2008"], style={"fontSize": "15px", "fontWeight": "700", "margin": "0 0 2px"}),
            rx.el.p(AppState.ck["y2008_why"], style={**_BODY, "margin": "0 0 6px"}),
            rx.box(
                rx.cond(AppState.land_2008_text != "",
                        rx.el.p(AppState.land_2008_text, style={**_BODY, "margin": "0 0 6px", "fontWeight": "600"})),
                rx.cond(AppState.land_2008_failed,
                        rx.el.p(AppState.ck["y2008_failed"], style={**_BODY, "margin": "0 0 6px"})),
                role="status",
            ),
            rx.cond(
                AppState.land_2008_shown,
                rx.button(AppState.ck["y2008_back"], on_click=AppState.hide_2008, size="2", variant="soft",
                          color_scheme=ACCENT),
                rx.button(rx.cond(AppState.land_2008_busy, AppState.ck["y2008_wait"], AppState.ck["y2008_show"]),
                          on_click=AppState.show_2008, disabled=AppState.land_2008_busy, size="2", variant="soft",
                          color_scheme=ACCENT),
            ),
            rx.el.p(AppState.ck["y2008_limit"], style={**_BODY, "fontSize": "13px", "margin": "6px 0 0"}, color=MUTED),
            border_top=BORDER, padding="10px 0",
        ),
    )


def checklist_card(id_prefix: str) -> rx.Component:
    """``id_prefix``: the page holds the card twice, in the side panel and in the phone sheet."""
    title_id = f"{id_prefix}-checklist"
    return rx.cond(
        AppState.checklist.length() > 0,
        rx.el.section(
            rx.el.h2(AppState.ck["title"], id=title_id,
                     style={"fontSize": "17px", "fontWeight": "700", "lineHeight": "1.3", "margin": "0"}),
            rx.el.p(AppState.ck["intro"], style={**_BODY, "margin": "4px 0 8px"}, color=MUTED),
            rx.el.ul(rx.foreach(AppState.checklist, _point), aria_live="polite",
                     style={"margin": "0", "padding": "0"}),
            _land_2008(),
            rx.box(
                rx.el.h3(AppState.ck["how"], style={"fontSize": "15px", "fontWeight": "700", "margin": "0 0 6px"}),
                rx.el.ol(*[_step(*step) for step in HOW],
                         style={"margin": "0", "paddingLeft": "20px", "listStyle": "decimal"}),
                border_top=BORDER, padding_top="10px",
            ),
            rx.el.p(AppState.ck["unseen"], style={**_BODY, "fontSize": "13px", "margin": "6px 0 10px"},
                    color=MUTED),
            rx.button(
                rx.cond(AppState.sheet_busy, rx.spinner(size="1"), rx.icon("printer", size=16, aria_hidden="true")),
                AppState.ck["sheet"], on_click=AppState.make_sheet, disabled=AppState.sheet_busy,
                size="3", width="100%", color_scheme=ACCENT,
                style={"backgroundColor": f"var(--{ACCENT}-11)", "color": "white", "fontSize": "15px",
                       "height": "auto", "minHeight": "44px", "whiteSpace": "normal"},
            ),
            rx.box(
                rx.cond(AppState.sheet_busy, rx.text(AppState.ck["sheet_wait"], style=_BODY)),
                rx.cond(AppState.sheet_failed, rx.text(AppState.ck["sheet_failed"], style=_BODY,
                                                       color="var(--red-11)")),
                role="status",
            ),
            rx.el.p(AppState.ck["sheet_note"], style={**_BODY, "fontSize": "13px", "margin": "6px 0 0"},
                    color=MUTED),
            aria_labelledby=title_id,
            # relative: holds the screen-reader text, which would otherwise stretch the whole page.
            style={"padding": "14px 0", "borderBottom": BORDER, "width": "100%", "position": "relative"},
        ),
    )
