"""The ground heat tab, for both pages."""

from __future__ import annotations

import reflex as rx

from .accessible import scrollable

from .layout import BORDER, MUTED, PROPERTY_COLOR


def _table(S) -> rx.Component:
    def cell(value, tag=rx.el.td, **props) -> rx.Component:
        return tag(value, padding="3px 10px 3px 0", text_align="right", font_weight="400", **props)

    heads = ("heat_day_property", "heat_day_around", "heat_night_property", "heat_night_around")
    keys = ("day_property", "day_around", "night_property", "night_around")
    return rx.el.details(
        rx.el.summary(S.tr["see_numbers"], cursor="pointer", padding="4px 0",
                      font_size="var(--font-size-2)", color="var(--accent-11)"),
        rx.box(
            rx.el.table(
                rx.el.caption(S.tr["heat_caption"], text_align="left", color=MUTED, padding_bottom="4px"),
                rx.el.thead(rx.el.tr(
                    cell(S.tr["cobertura_ano"], rx.el.th, scope="col", color=MUTED),
                    *[cell(S.tr[h], rx.el.th, scope="col", color=MUTED) for h in heads])),
                rx.el.tbody(rx.foreach(S.heat_table, lambda r: rx.el.tr(
                    cell(r["year"], rx.el.th, scope="row"), *[cell(r[k]) for k in keys],
                    border_top=BORDER))),
                font_size="var(--font-size-1)", width="100%", max_width="560px",
                style={"borderCollapse": "collapse"},
            ),
            overflow_x="auto", width="100%", **scrollable(S.tr["see_numbers"]),
        ),
        width="100%",
    )


def heat_tab(S, chart_box, wrap_id: str, filename: str) -> rx.Component:
    number = lambda h: rx.vstack(                                                     # noqa: E731
        rx.text(h["part"], size="1", color=MUTED),
        rx.text(h["number"], size="6", weight="bold", white_space="nowrap"),
        rx.text(h["text"], size="2"),
        rx.text(h["span"], size="1", color=MUTED),
        spacing="0", border_left=f"3px solid {PROPERTY_COLOR}", padding_left="10px",
    )
    return rx.vstack(
        rx.text(S.tr["heat_what"], size="2"),
        rx.button(rx.cond(S.heat_running, S.tr["calculando"], S.tr["heat_run"]),
                  on_click=S.run_heat, disabled=S.heat_running, size="1"),
        rx.cond(S.heat_failed, rx.callout(S.tr["heat_failed"], icon="triangle-alert",
                                          color_scheme="amber", size="1")),
        rx.cond(
            S.heat_rows,
            rx.vstack(
                rx.cond(S.heat_too_small, rx.callout(S.tr["heat_too_small"], icon="info",
                                                     color_scheme="gray", size="1")),
                rx.flex(rx.foreach(S.heat_headline, number), gap="12px 28px", wrap="wrap"),
                chart_box(S.heat_chart, wrap_id, filename, "320px", max_width="760px"),
                _table(S),
                spacing="3", width="100%",
            ),
        ),
        rx.text(S.tr["heat_source"], size="1", color=MUTED, padding_bottom="2px"),
        spacing="3", width="100%", padding=["10px 0", "10px 0", "10px 14px"],
    )
