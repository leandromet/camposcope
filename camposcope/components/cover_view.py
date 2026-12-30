"""The top of the land-cover tab, for both pages: the sentence before the chart, the
property against its surroundings, and the two ends of the series.

``S`` is the page's state class; both carry the same names (``cover_sentence`` …) over their own
result rows, and ``services/cover_summary.py`` holds the rules.
"""

from __future__ import annotations

import reflex as rx

from .accessible import scrollable

from .layout import BORDER, MUTED, PROPERTY_COLOR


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


def then_and_now(S, chart_box, wrap_id: str, filename: str) -> rx.Component:
    """The two ends of the series, and the same numbers as a table for whoever cannot see the chart
    or wants to copy them."""
    rows = S.then_now_rows
    first = rows[0]

    def cell(value, tag=rx.el.td, **props) -> rx.Component:
        return tag(value, **{"padding": "3px 8px 3px 0", "text_align": "right", "font_weight": "400",
                             "white_space": "nowrap", **props})

    def heading(value, **props) -> rx.Component:
        return cell(value, rx.el.th, scope="col", color=MUTED, **props)

    label = {"text_align": "left", "white_space": "normal"}
    return rx.cond(
        rows,
        rx.vstack(
            rx.text(S.tr["then_now_title"], size="2", weight="bold"),
            chart_box(S.then_now_figure, wrap_id, filename, S.then_now_height, max_width="560px"),
            rx.el.details(
                rx.el.summary(S.tr["see_numbers"], cursor="pointer", padding="4px 0",
                              font_size="var(--font-size-2)", color="var(--accent-11)"),
                rx.box(
                    rx.el.table(
                        rx.el.caption(S.tr["then_now_caption"], text_align="left", color=MUTED,
                                      padding_bottom="4px"),
                        rx.el.thead(rx.el.tr(
                            heading(S.tr["cobertura_classe"], **label),
                            heading(first["year_a"].to_string()), heading("ha"),
                            heading(first["year_b"].to_string()), heading("ha"),
                            heading(S.tr["then_now_change"], white_space="normal"),
                        )),
                        rx.el.tbody(rx.foreach(rows, lambda r: rx.el.tr(
                            cell(r["label"], rx.el.th, scope="row", **label),
                            cell(r["text_a"]), cell(r["ha_a"]), cell(r["text_b"]), cell(r["ha_b"]),
                            cell(r["change"]),
                            border_top=BORDER,
                        ))),
                        font_size="var(--font-size-1)", width="100%", max_width="640px",
                        style={"borderCollapse": "collapse"},
                    ),
                    overflow_x="auto", width="100%", **scrollable(S.tr["see_numbers"]),
                ),
                width="100%",
            ),
            spacing="1", width="100%",
        ),
    )


def overview(S, chart_box, wrap_id: str, filename: str, years: rx.Component) -> rx.Component:
    """On a computer, a third for the two ends of the series and two thirds for ``years``, the chart
    of every year beside its table, under one line of reading. Narrower, one below the other
    (components/fold.py has the style)."""
    return rx.el.div(
        rx.el.div(
            rx.box(sentence(S)), rx.box(difference(S)),
            rx.box(then_and_now(S, chart_box, wrap_id, filename)), rx.box(years),
            class_name="cs-cover-grid",
        ),
        class_name="cs-cover",
    )
