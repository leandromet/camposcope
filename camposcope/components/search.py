"""The unified search box and its result lists (doc/11-search-and-navigation.md).

One field resolves five kinds of input and **says how it read them** before
acting. That echo line is not decoration: it is what stops a transposed
coordinate pair or a mistyped code from quietly resolving somewhere plausible
and wrong.

Three result lists appear below it, and they are deliberately different in
kind: a município, a território (terra indígena or unidade de conservação) or a
place **frames the map**, while a CAR registration **is selected**. Finding a
place and identifying a registration are different acts, and the UI never blurs
them (constraint C4).
"""

from __future__ import annotations

import reflex as rx

from ..config.datasets import TERRITORIOS
from ..state import AppState
from .accessible import announce, row_button
from .fold import area
from .layout import ACCENT, BORDER, MUTED, section

#: One colour per resolver, so the echo line is scannable without being read.
_ECHO_COLOR = {
    "codigo": "grass",
    "cep": "cyan",
    "coordenada": "blue",
    "municipio": "amber",
    "territorio": "purple",
    "lugar": "gray",
    "erro": "red",
}


def _echo_line() -> rx.Component:
    """"lido como: coordenada -12.4979, -55.4977"."""
    return rx.cond(
        AppState.echo,
        rx.hstack(
            rx.text(AppState.tr["search_read_as"], size="1", color=MUTED,
                    flex_shrink="0"),
            rx.badge(
                AppState.echo,
                size="1",
                color_scheme=rx.match(
                    AppState.echo_kind,
                    *[(k, v) for k, v in _ECHO_COLOR.items()],
                    "gray",
                ),
                variant="soft",
                # A place echo carries a hint ("clique no imóvel…") longer
                # than the sidebar; a badge does not wrap by default.
                style={"whiteSpace": "normal", "height": "auto", "maxWidth": "100%"},
            ),
            spacing="2",
            align="center",
            width="100%",
            wrap="wrap",
        ),
    )


def _search_as_place_link() -> rx.Component:
    """"Search as an address instead" — under a município or território
    reading only. The local resolvers win by design, so this is the user's
    way to overrule them without rephrasing the query."""
    return rx.cond(
        AppState.can_search_as_place,
        rx.el.button(
            rx.hstack(
                rx.icon("map-pin", size=12),
                rx.text(AppState.tr["search_as_place"], size="1"),
                spacing="1", align="center",
            ),
            type="button", class_name="cs-plain", on_click=AppState.search_as_place,
            style={"textDecoration": "underline", "minHeight": "24px"},
        ),
    )


#: Precision → badge colour. A street-level hit and a town-level one must not
#: look alike: the first is a pin, the second only a framed area.
_PRECISION_COLOR = {
    "endereco": "grass", "rua": "grass", "cep": "cyan", "bairro": "amber",
    "cidade": "amber", "regiao": "gray", "lugar": "gray",
}


def precision_badge(precision) -> rx.Component:
    return rx.badge(
        rx.match(
            precision,
            *[(k, AppState.tr[f"precision_{k}"]) for k in _PRECISION_COLOR],
            AppState.tr["precision_lugar"],
        ),
        size="1", variant="soft", flex_shrink="0",
        color_scheme=rx.match(
            precision, *[(k, v) for k, v in _PRECISION_COLOR.items()], "gray",
        ),
    )


def _search_field() -> rx.Component:
    return rx.vstack(
        rx.hstack(
            rx.input(
                rx.input.slot(rx.icon("search", size=14)),
                placeholder=AppState.tr["search_placeholder"],
                aria_label=AppState.tr["search_title"], type="search", enter_key_hint="search",
                value=AppState.query,
                on_change=AppState.set_query,
                on_key_down=lambda key: rx.cond(
                    key == "Enter", AppState.submit_search, rx.noop()
                ),
                size="2",
                width="100%",
            ),
            rx.cond(
                AppState.query,
                rx.icon_button(
                    rx.icon("x", size=14),
                    on_click=AppState.clear_search, aria_label=AppState.tr["search_clear"],
                    size="2",
                    variant="soft",
                    color_scheme="gray",
                ),
            ),
            spacing="1",
            width="100%",
        ),
        announce(_echo_line()),
        _search_as_place_link(),
        rx.button(
            rx.cond(
                AppState.searching | AppState.searching_place,
                AppState.tr["search_button_busy"],
                AppState.tr["search_button"],
            ),
            on_click=AppState.submit_search,
            disabled=AppState.searching | AppState.searching_place,
            size="2",
            width="100%",
        ),
        spacing="2",
        width="100%",
    )


def _municipio_hits() -> rx.Component:
    return rx.cond(
        AppState.municipio_hits,
        rx.vstack(
            rx.text(AppState.tr["search_municipios_heading"], size="1",
                    weight="medium", color=MUTED),
            rx.foreach(
                AppState.municipio_hits,
                lambda m: row_button(
                    rx.text(f"{m['nome']} / {m['uf']}", size="1", weight="medium"),
                    on_click=AppState.choose_municipio(m["cod_municipio_ibge"]),
                ),
            ),
            spacing="1",
            width="100%",
        ),
    )


def _territorio_hits() -> rx.Component:
    """Terras indígenas and unidades de conservação. Framing only — no
    property is selected from here, exactly as with a município or a place.

    Each row carries the hue its layer draws in, so the list and the map are
    the same two colours; the second line is the demarcation phase and ethnic
    group for a terra indígena, or the category and administrative sphere for
    a unidade de conservação, whichever the row is.
    """
    return rx.cond(
        AppState.territorio_hits,
        rx.vstack(
            rx.text(AppState.tr["search_territorios_heading"], size="1",
                    weight="medium", color=MUTED),
            rx.foreach(
                AppState.territorio_hits,
                lambda t: row_button(
                    rx.hstack(
                        rx.box(
                            width="8px", height="8px", border_radius="2px",
                            flex_shrink="0",
                            background=rx.cond(
                                t["tipo"] == "indigena",
                                f"#{TERRITORIOS['indigena']['color']}",
                                f"#{TERRITORIOS['conservacao']['color']}",
                            ),
                        ),
                        rx.text(t["nome"], size="1", weight="medium"),
                        spacing="2", align="center", wrap="wrap",
                    ),
                    rx.hstack(
                        rx.text(t["uf"], size="1", color=MUTED),
                        rx.text(t["detalhe"], size="1", color=MUTED),
                        spacing="2", wrap="wrap",
                    ),
                    on_click=AppState.choose_territorio(t["tipo"], t["codigo"]),
                ),
            ),
            rx.text(AppState.tr["search_territorios_note"], size="1", color=MUTED),
            spacing="1",
            width="100%",
        ),
    )


def _place_hits() -> rx.Component:
    """Geocoded places. Framing only — no property is selected from here."""
    return rx.cond(
        AppState.place_hits,
        rx.vstack(
            rx.text(AppState.tr["search_places_heading"], size="1",
                    weight="medium", color=MUTED),
            rx.foreach(
                AppState.place_hits,
                lambda p, i: row_button(
                    rx.hstack(
                        rx.text(p["title"], size="1", weight="medium"),
                        rx.spacer(),
                        precision_badge(p["precision"]),
                        spacing="2", align="start", width="100%",
                    ),
                    rx.cond(
                        p["subtitle"],
                        rx.text(p["subtitle"], size="1", color=MUTED),
                    ),
                    on_click=AppState.choose_place(i),
                ),
            ),
            rx.text(AppState.tr["search_places_note"], size="1", color=MUTED),
            rx.text(AppState.place_attribution, size="1",
                    color=MUTED, padding_bottom="2px"),
            spacing="1",
            width="100%",
        ),
    )


def candidate_chooser(on_map: bool = False) -> rx.Component:
    """Shown when a click or coordinate lands on more than one registration.

    The first, the largest, is already open: whoever clicked cannot know which
    to choose. This box says so and offers the others (decision D7).

    ``on_map``: on a computer it appears over the map, where the click was. In
    the side panel it stood above whatever the user had scrolled to, and the
    click looked as if it had done nothing. The phone sheet keeps
    its own copy and scrolls to it.
    """
    box = dict(
        position="absolute", top="12px", left="50%", transform="translateX(-50%)",
        width="min(380px, calc(100% - 24px))", max_height="calc(100% - min(var(--cs-foot, 0px), 45vh) - 40px)",
        overflow_y="auto", z_index="996", padding="12px 14px",
        background="var(--color-panel-solid)", border=f"2px solid var(--{ACCENT}-9)",
        border_radius="var(--radius-3)", box_shadow="0 4px 18px rgba(0,0,0,.35)",
        display=["none", "none", "block", "block"], class_name="cs-choose",
    ) if on_map else dict(
        width="100%", padding_y="8px",
        on_mount=rx.call_script(
            "document.querySelectorAll('.cs-choose-sheet').forEach(function(e){e.scrollIntoView({block:'nearest'})})"),
        class_name="cs-choose-sheet",
    )
    return rx.cond(
        AppState.candidates,
        rx.box(
            rx.vstack(
                rx.hstack(
                    rx.text(AppState.tr["search_candidates_note"], size="2", weight="medium", flex="1"),
                    rx.el.button(rx.icon("x", size=18, aria_hidden="true"), type="button", class_name="cs-plain",
                                 on_click=AppState.dismiss_candidates, aria_label=AppState.tr["candidates_close"],
                                 min_width="28px", min_height="28px"),
                    align="start", spacing="2", width="100%",
                ),
                rx.foreach(
                    AppState.candidates,
                    lambda c: rx.cond(
                        c["cod_imovel"] == AppState.imovel["cod_imovel"],
                        rx.box(
                            rx.text(f"{c['area_declarada_ha']} ha", size="2", weight="bold", as_="span"),
                            rx.text(" · ", AppState.tr["candidates_open"], size="2", as_="span"),
                            padding="6px 8px", border_left=f"4px solid var(--{ACCENT}-9)",
                            background="var(--accent-3)", border_radius="var(--radius-2)", aria_current="true",
                        ),
                        row_button(
                            rx.text(f"{c['area_declarada_ha']} ha", size="2", weight="bold"),
                            rx.text(c["condicao"], size="1", color=MUTED),
                            on_click=AppState.choose_candidate(c["cod_imovel"]),
                        ),
                    ),
                ),
                spacing="2", width="100%",
            ),
            role="region", aria_live="polite", aria_label=AppState.tr["search_candidates_note"],
            **box,
        ),
    )


def municipio_browser() -> rx.Component:
    """A paged, geometry-less list of one município's registrations."""
    return rx.cond(
        AppState.municipio_list,
        area(
            AppState.tr["municipio_browser_title"], "list",
            rx.hstack(
                rx.text(
                    f"{AppState.municipio_total} {AppState.tr['municipio_browser_total']}",
                    size="1", color=MUTED,
                ),
                rx.spacer(),
                rx.text(AppState.municipio_page_label, size="1", color=MUTED),
                width="100%",
            ),
            rx.foreach(
                AppState.municipio_list,
                lambda c: row_button(
                    rx.text(c["cod_imovel"], size="1", font_family="monospace",
                           style={"overflowWrap": "anywhere"}),
                    rx.hstack(
                        rx.text(f"{c['area_declarada_ha']} ha", size="1",
                                weight="bold"),
                        rx.text(c["condicao"], size="1", color=MUTED),
                        spacing="2", wrap="wrap",
                    ),
                    on_click=AppState.choose_candidate(c["cod_imovel"]),
                ),
            ),
            rx.hstack(
                rx.button(AppState.tr["municipio_browser_prev"],
                          on_click=AppState.prev_municipio_page,
                          disabled=AppState.municipio_page <= 0,
                          size="1", variant="soft"),
                rx.spacer(),
                rx.button(AppState.tr["municipio_browser_next"],
                          on_click=AppState.next_municipio_page,
                          disabled=AppState.municipio_page + 1
                          >= AppState.municipio_pages,
                          size="1", variant="soft"),
                width="100%",
            ),
        ),
    )


def search_panel() -> rx.Component:
    """Note: ``candidate_chooser()`` is NOT called from here (it used to
    be) — it's shown separately, outside whatever collapsible group this
    panel ends up inside, because a pending pick is something the user has
    to act on, not a search-form field that's fine to hide by default.
    See ``pages/index.py::_mobile_sheet()``, where that distinction is what
    the "Busca" accordion is scoped to exclude."""
    return section(
        AppState.tr["search_title"],
        _search_field(),
        announce(rx.cond(
            AppState.search_error,
            rx.callout(AppState.search_error, icon="triangle-alert",
                       color_scheme="amber", size="1"),
        ), urgent=True),
        announce(rx.cond(
            AppState.sicar_error,
            rx.callout(AppState.sicar_error, icon="triangle-alert",
                       color_scheme="amber", size="1"),
        ), urgent=True),
        _municipio_hits(),
        _territorio_hits(),
        _place_hits(),
    )
