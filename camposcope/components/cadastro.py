"""The cadastral record card — where constraint C4 lives.

Every field is shown **verbatim** from the CAR. ``condicao`` gets no traffic
light, no badge colour and no rewording: the moment it becomes a colour,
Camposcope is issuing a verdict (doc/01-premises.md §5). Field VALUES are
never translated (translations/__init__.py explains why); field LABELS —
"Área declarada", "Município" — are, through ``AppState.tr``.

The declared-vs-computed area row is the one thing on this card that is *ours*
rather than the cadastre's, and it is labelled as such (decision D6).
"""

from __future__ import annotations

import reflex as rx

from ..state import AppState
from .fold import area, fold
from .layout import BORDER, MUTED


def _row(label, value, *, mono: bool = False, emphasis: bool = False) -> rx.Component:
    """A label/value line. Both cells get ``overflow_wrap="anywhere"`` and
    ``min_width="0"`` — a full SICAR code (``_overlaps()`` puts one in the
    LABEL slot; the main código row puts one in the value slot) is a long
    run of digits and dots with no space for the browser's default line
    breaking to use, and ``flex_shrink="0"`` on the old label cell refused
    to shrink it at all. Without both fixes, that one long, unbroken string
    forces this row — and every ancestor up to the sidebar/sheet — wider
    than its container instead of wrapping onto a second line, which is
    what actually produced the sideways overflow on a narrow phone."""
    return rx.hstack(
        rx.text(label, size="1", color=MUTED, flex="0 1 auto", min_width="0",
                style={"overflowWrap": "anywhere"}),
        rx.spacer(),
        rx.text(
            value,
            size="1",
            weight=rx.cond(emphasis, "bold", "regular"),
            font_family=rx.cond(mono, "monospace", "inherit"),
            text_align="right",
            flex="1 1 auto", min_width="0",
            style={"overflowWrap": "anywhere"},
        ),
        width="100%",
        align="start",
        spacing="2",
    )


def _disclosure_box(text) -> rx.Component:
    """The permanent, non-dismissible C4 statement box, shared by both card
    kinds. ``margin_bottom`` (new) gives the footnote room before whatever
    section follows (ZONAS) — without it the box's own bottom border sat
    right against that section's top edge, on top of them both, reading as
    one unbroken block."""
    return rx.box(
        rx.text(text, size="1", color=MUTED, line_height="1.45"),
        padding="8px 10px",
        background="var(--gray-2)",
        border=BORDER,
        border_radius="var(--radius-2)",
        margin_top="6px",
        margin_bottom="6px",
    )


def _area_block() -> rx.Component:
    """Declared vs. computed. The disagreement is information, not an error."""
    return rx.vstack(
        _row(AppState.tr["cadastro_area_declarada"],
             f"{AppState.area_declarada_ha} ha", emphasis=True),
        _row(f"{AppState.tr['cadastro_area_utm']} {AppState.area_utm_zone}",
             f"{AppState.area_calculada_ha} ha"),
        _row(AppState.tr["cadastro_area_local"], f"{AppState.area_local_ha} ha"),
        rx.text(AppState.tr["cadastro_area_note"], size="1", color=MUTED, line_height="1.45"),
        rx.cond(
            AppState.area_flagged,
            rx.callout(
                # Two static fragments around the interpolated numbers, not a
                # single "{delta}"/"{pct}" template string with .replace()
                # called on it — Var has no string .replace(); plain f-string
                # interpolation (used everywhere else in this app) is what
                # actually produces a valid reactive Var expression.
                f"{AppState.tr['cadastro_area_disagreement_prefix']} "
                f"{AppState.area_delta_ha} ha ({AppState.area_delta_pct}%). "
                f"{AppState.tr['cadastro_area_disagreement_suffix']}",
                icon="ruler",
                color_scheme="amber",
                size="1",
            ),
        ),
        spacing="1",
        width="100%",
    )


def _overlaps() -> rx.Component:
    return rx.cond(
        AppState.overlaps,
        rx.vstack(
            rx.text(AppState.tr["cadastro_sobreposicoes"], size="1",
                    weight="medium", color=MUTED),
            rx.foreach(
                AppState.overlaps,
                lambda o: _row(
                    o["cod_imovel"],
                    f"{o['overlap_ha']} ha ({o['overlap_pct_do_imovel']}%)",
                    mono=True,
                ),
            ),
            spacing="1",
            width="100%",
            padding_top="2",
        ),
    )


def _imovel_details_card() -> rx.Component:
    """A real CAR record: the fields in an area that opens and closes, and
    the disclosure outside it, because the disclosure is permanent and
    non-dismissible by constraint C4 (see the module docstring)."""
    return rx.box(
        area(
            AppState.tr["cadastro_title"], "file-text",
            fold(rx.vstack(
                rx.box(
                    rx.text(AppState.tr["cadastro_codigo"], size="1", color=MUTED),
                    rx.text(AppState.imovel["cod_imovel"], size="1", font_family="monospace",
                            style={"overflowWrap": "anywhere"}),
                ),
                _row(AppState.tr["cadastro_municipio"],
                     f"{AppState.imovel['municipio']} / {AppState.imovel['uf']}"),
                _area_block(),
                _row(AppState.tr["cadastro_modulos_fiscais"],
                     AppState.imovel["m_fiscal"]),
                _row(AppState.tr["cadastro_tipo"], AppState.imovel["tipo_imovel"]),
                _row(AppState.tr["cadastro_status"], AppState.imovel["status_imovel"]),
                # Verbatim, in full, no truncation, no icon, no colour (C4).
                # Only the LABEL "Condição" is translated — the value never is.
                rx.vstack(
                    rx.text(AppState.tr["cadastro_condicao"], size="1", color=MUTED),
                    rx.text(AppState.imovel["condicao"], size="1"),
                    spacing="1", width="100%", align_items="start",
                ),
                _row(AppState.tr["cadastro_registrado_em"],
                     AppState.imovel["dat_criacao"]),
                _row(AppState.tr["cadastro_atualizado_em"],
                     rx.cond(AppState.imovel["data_atualizacao"],
                             AppState.imovel["data_atualizacao"],
                             AppState.tr["cadastro_nao_informada"])),
                # The fields always fit; what can be long is this list.
                _overlaps(),
                spacing="2", width="100%",
            )),
        ),
        # Permanent and non-dismissible. This is the whole posture of the
        # app in one line (constraint C4). AppState.disclosure already
        # reads config/sicar.py's DISCLOSURE_PT/DISCLOSURE_EN directly —
        # the one legal statement, not duplicated into this table.
        rx.text(AppState.tr["address_notice"], size="1", color=MUTED, margin_top="6px"),
        _disclosure_box(AppState.disclosure),
        width="100%",
    )


def _square_card() -> rx.Component:
    """The floor tier: no CAR record here, a synthetic 500 ha square
    instead. Mirrors the Canada page's own ``_square_card``
    (``canada/components/parcel_card.py``), CAR-flavoured."""
    return rx.box(
        area(
            AppState.tr["square_title"], "square-dashed",
            rx.text(rx.cond(AppState.car_offline, AppState.tr["square_offline_note"], AppState.tr["square_note"]),
                    size="1", color=MUTED, line_height="1.45"),
            _row(AppState.tr["square_coordinate"], AppState.imovel["coordinates"],
                 mono=True),
            _row(AppState.tr["square_area"], "500 ha", emphasis=True),
        ),
        _disclosure_box(AppState.tr["square_disclosure"]),
        width="100%",
    )


def cadastral_card() -> rx.Component:
    return rx.cond(
        AppState.has_imovel,
        rx.cond(
            AppState.imovel["kind"] == "square",
            _square_card(),
            _imovel_details_card(),
        ),
    )


def zones_panel() -> rx.Component:
    return rx.cond(
        AppState.zones,
        area(
            AppState.tr["zonas_title"], "circle-dot-dashed",
            rx.foreach(
                AppState.zones,
                lambda z: rx.hstack(
                    rx.text(z["zone_label"], size="1"),
                    rx.spacer(),
                    rx.text(f"{z['area_ha']} ha", size="1", color=MUTED),
                    width="100%", padding_right="26px",
                ),
            ),
            info=AppState.tr["zonas_note"],
        ),
    )
