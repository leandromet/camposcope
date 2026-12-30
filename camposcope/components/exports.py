"""The download dialog: the property workbook and the paper-friendly report.

Ported in structure from Naturametrics' ``components/exports.py`` — a dialog
rather than a sidebar section, same reason: the sidebar already carries the
search panel and results tabs, and this sits beside "Como citar" in the
header instead. Camposcope has no multi-property selection (see
``services/exports.py``'s own docstring), so unlike Naturametrics there is
only one section here, not two: the workbook, then the laid-out report
(PDF/HTML, ``_report_block``, doc/13 §7).
"""

from __future__ import annotations

import plotly.graph_objects as go
import reflex as rx

from ..state import AppState
from .share_image import share_image_block


def _check(label: str, detail: str, checked, on_change) -> rx.Component:
    return rx.el.label(
        rx.checkbox(aria_label=label, checked=checked, on_change=on_change, size="2",
                    color_scheme="grass", margin_top="2px"),
        rx.vstack(
            rx.text(label, size="2", weight="medium", as_="span"),
            rx.text(detail, size="1", as_="span", color="var(--gray-11)",
                    style={"lineHeight": "1.35"}),
            spacing="0", align_items="start",
        ),
        style={"display": "flex", "gap": "12px", "alignItems": "flex-start", "width": "100%", "cursor": "pointer"},
    )


def _status() -> rx.Component:
    return rx.vstack(
        rx.cond(
            AppState.export_busy,
            rx.hstack(
                rx.spinner(size="1"),
                rx.text(AppState.export_stage, size="1"),
                spacing="2", align="center", width="100%",
            ),
            rx.fragment(),
        ),
        rx.cond(
            AppState.export_error != "",
            rx.callout(AppState.export_error, icon="triangle-alert",
                      color_scheme="red", size="1", width="100%"),
            rx.fragment(),
        ),
        rx.cond(
            AppState.export_result != "",
            rx.callout(AppState.export_result, icon="circle-check",
                      color_scheme="grass", size="1", width="100%"),
            rx.fragment(),
        ),
        spacing="2", width="100%",
    )


def _plotly_preload() -> rx.Component:
    """A hidden 1×1 chart: ``window.Plotly`` only exists once an ``rx.plotly``
    has mounted (its bundle loads lazily), and the PDF's charts are
    rasterised in this browser by ``Plotly.toImage`` (doc/13 §2.7)."""
    return rx.box(
        rx.plotly(data=go.Figure(), width="1px", height="1px"),
        aria_hidden="true",
        style={"position": "absolute", "width": "1px", "height": "1px",
               "overflow": "hidden", "opacity": 0, "pointerEvents": "none"},
    )


def _report_block() -> rx.Component:
    """The shared "Relatório / Report" block (doc/13 §2.9, §7)."""
    return rx.vstack(
        rx.text(AppState.tr["report_section_title"], size="2", weight="medium"),
        rx.text(AppState.tr["report_section_desc"], size="1",
                color="var(--gray-11)", style={"lineHeight": "1.4"}),
        _check(AppState.tr["report_check_maps_label"],
               AppState.tr["report_check_maps_detail"],
               AppState.exp_report_maps, AppState.toggle_exp_report_maps),
        _check(AppState.tr["report_check_figures_label"],
               AppState.tr["report_check_figures_detail"],
               AppState.exp_report_figures, AppState.toggle_exp_report_figures),
        _check(AppState.tr["report_check_tables_label"],
               AppState.tr["report_check_tables_detail"],
               AppState.exp_report_tables, AppState.toggle_exp_report_tables),
        _check(AppState.tr["report_check_appendix_label"],
               AppState.tr["report_check_appendix_detail"],
               AppState.exp_report_appendix, AppState.toggle_exp_report_appendix),
        rx.hstack(
            rx.button(
                rx.icon("file-text", size=14),
                AppState.tr["report_pdf_button"],
                on_click=AppState.start_report("pdf"),
                disabled=AppState.report_disabled,
                size="2", color_scheme="grass", flex="1",
            ),
            rx.button(
                rx.icon("file-code", size=14),
                AppState.tr["report_html_button"],
                on_click=AppState.start_report("html"),
                disabled=AppState.report_disabled,
                size="2", variant="soft", color_scheme="grass",
            ),
            spacing="2", width="100%",
        ),
        rx.cond(
            AppState.report_busy,
            rx.hstack(rx.spinner(size="1"), rx.text(AppState.report_stage, size="1"),
                      spacing="2", align="center", width="100%"),
            rx.cond(
                AppState.report_disabled_reason != "",
                rx.hstack(rx.icon("info", size=13, color="var(--gray-10)"),
                          rx.text(AppState.report_disabled_reason, size="1",
                                  color="var(--gray-11)"),
                          spacing="2", align="center", width="100%"),
                rx.fragment(),
            ),
        ),
        rx.cond(
            AppState.report_error != "",
            rx.callout(AppState.report_error, icon="triangle-alert",
                       color_scheme="red", size="1", width="100%"),
            rx.fragment(),
        ),
        rx.cond(
            AppState.report_result != "",
            rx.callout(AppState.report_result, icon="circle-check",
                       color_scheme="grass", size="1", width="100%"),
            rx.fragment(),
        ),
        _plotly_preload(),
        spacing="3", align_items="start", width="100%", position="relative",
    )


def export_dialog() -> rx.Component:
    return rx.dialog.root(
        rx.dialog.trigger(
            rx.button(
                rx.icon("download", size=15),
                rx.text(AppState.tr["download_button"],
                       display=["none", "none", "block", "block"]),
                size="1", variant="soft", color_scheme="gray",
                aria_label=AppState.tr["download_button"],
            )
        ),
        rx.dialog.content(
            rx.dialog.title(AppState.tr["export_dialog_title"]),
            rx.dialog.description(
                AppState.tr["export_dialog_desc"],
                size="2", color="var(--gray-11)", margin_bottom="0.75rem",
            ),
            rx.scroll_area(
                rx.vstack(
                    rx.hstack(
                        rx.text(AppState.imovel["cod_imovel"], size="2", weight="bold", word_break="break-all"),
                        rx.spacer(),
                        rx.cond(
                            AppState.has_imovel,
                            rx.badge(AppState.imovel["municipio"], size="1",
                                    variant="soft", color_scheme="grass"),
                            rx.badge(AppState.tr["download_workbook_hint"], size="1",
                                    variant="soft", color_scheme="gray"),
                        ),
                        width="100%", align="center",
                    ),
                    rx.text(AppState.tr["workbook_desc"], size="1",
                           color="var(--gray-11)", style={"lineHeight": "1.45"}),
                    _check(
                        AppState.tr["check_gbif_label"],
                        AppState.tr["check_gbif_detail"],
                        AppState.exp_include_gbif, AppState.toggle_exp_include_gbif,
                    ),
                    rx.button(
                        rx.icon("download", size=14),
                        AppState.tr["download_workbook_button"],
                        on_click=AppState.download_imovel_workbook,
                        disabled=~AppState.has_imovel | AppState.export_busy,
                        size="2", color_scheme="grass", width="100%",
                    ),

                    rx.divider(),
                    _report_block(),
                    share_image_block(AppState, AppState.lang, AppState.imovel["kind"] == "imovel"),

                    rx.divider(),
                    _status(),
                    spacing="4", align_items="start", width="100%",
                ),
                type="auto", scrollbars="vertical",
                style={"maxHeight": "62vh", "paddingRight": "1rem"},
            ),
            rx.flex(
                # A plain button driving export_open directly, not
                # rx.dialog.close — Naturametrics' components/exports.py hit
                # a prop-cloning issue with Dialog.Close on a button whose
                # on_click also needs to reset export-panel state; the same
                # shape is used here defensively even though Camposcope's own
                # citation dialog uses rx.dialog.close without trouble (it
                # has no state to reset on close).
                rx.button(AppState.tr["export_close_button"], size="2", variant="soft",
                         on_click=AppState.set_export_open(False)),
                justify="end", margin_top="1rem",
            ),
            max_width=["94vw", "94vw", "480px", "480px"],
        ),
        open=AppState.export_open,
        on_open_change=AppState.set_export_open,
    )
