"""``/recuperar`` — where native vegetation could come back, in squares of 1 ha.

The same state as the main page, so the property chosen there is already open here
(doc/15-recuperar-pra-cra.md). The notice at the top is permanent, like the CAR one (C4, D9).
"""

from __future__ import annotations

import reflex as rx

from ..components.accessible import MAIN_ID, MAP_LABEL, announce, by_lang, labelled_switch, page_language, skip_link
from ..components.fold import area, fold, map_layers
from ..components.layout import ACCENT, BORDER, header
from ..components.map.leaflet_map import leaflet_map
from ..components.place_link import place_script
from ..components.search import candidate_chooser, search_panel
from ..config.datasets import BASEMAPS
from ..services.recover_images import IMAGES
from ..services.recover_report import LAW_URL
from ..state import AppState as S

CSS = """
.rec-main { display: flex; width: 100%; flex: 1; min-height: 0; }
.rec-map { flex: 1; position: relative; min-width: 0; }
.rec-panel { width: 470px; overflow-y: auto; padding: 14px 18px 60px; border-left: 1px solid var(--gray-5);
  background: var(--color-panel-solid); font-size: 15px; line-height: 1.5; }
.rec-panel h1 { font-size: 21px; font-weight: 700; line-height: 1.25; }
.rec-panel h3 { font-size: 15px; font-weight: 600; margin: 14px 0 2px; }
.rec-panel p { margin: 0 0 8px; }
.rec-soft { color: var(--gray-11); font-size: 14px; }
.rec-panel table { width: 100%; border-collapse: collapse; font-size: 14px; }
.rec-panel th, .rec-panel td { text-align: left; vertical-align: top; padding: 6px 10px 6px 0;
  border-bottom: 1px solid var(--gray-5); }
.rec-panel .rec-n { text-align: right; white-space: nowrap; padding-right: 0; }
.rec-panel .rec-mid { padding-right: 10px; }
.rec-more > summary { cursor: pointer; padding: 6px 0; color: var(--accent-11); font-weight: 600; font-size: 14px; }
.rec-panel li { margin: 0 0 6px 18px; list-style: disc; font-size: 14px; }
.rec-map .cs-squares { opacity: var(--rec-squares, .8) !important; }
.rec-map .rec-image { opacity: var(--rec-image, 1) !important; }
.rec-map.rec-no-squares .cs-squares { display: none; }
.rec-layers label { font-size: 14px; }
.rec-layers input[type=range] { width: 100%; height: 24px; accent-color: var(--accent-9); cursor: pointer; }
.rec-layers h3 { font-size: 14px; font-weight: 700; margin: 10px 0 4px; }
.rec-layers .rec-pick { display: flex; align-items: center; gap: 8px; min-height: 28px; cursor: pointer; }
.rec-layers .rec-pick input { accent-color: var(--accent-9); width: 16px; height: 16px; flex-shrink: 0; }
.rec-layers .rec-range-image { margin-bottom: 4px; }
.rec-layers [role=status] { margin: 6px 0; }
.rec-phone { display: none; }
@media (max-width: 767px) { .rec-phone { display: block; } }
@media (max-width: 767px), (max-height: 500px) and (orientation: landscape) {
  .rec-main { flex-direction: column; overflow-y: auto; display: block; }
  .rec-map { height: 46vh; }
  .rec-panel { width: 100%; border-left: 0; overflow: visible; } }
"""

V = S.recover_view


def _p(value, soft: bool = False) -> rx.Component:
    return rx.el.p(value, class_name="rec-soft" if soft else "")


def _bar() -> rx.Component:
    """The native share, with a mark at the percentage it is compared with."""
    return rx.box(
        rx.box(width=V["native_width"], height="100%", background="#1b7837", border_radius="4px 0 0 4px"),
        rx.box(position="absolute", left=V["mark_left"], top="-5px", bottom="-5px", width="3px", background="var(--gray-12)"),
        rx.text(V["mark"], size="1", weight="bold", position="absolute", left=V["mark_left"], top="24px",
                transform="translateX(-50%)", white_space="nowrap"),
        position="relative", height="18px", background="#efe9dc", border=BORDER, border_radius="4px",
        margin="10px 0 30px", aria_hidden="true",
    )


def _option(o) -> rx.Component:
    return rx.button(o["label"], on_click=S.set_recover_pct(o["pct"].to(float)), size="2",
                     variant=rx.cond(o["on"], "solid", "soft"), color_scheme=ACCENT, aria_pressed=rx.cond(o["on"], "true", "false"))


def _reserve() -> rx.Component:
    t = S.tr
    return rx.fragment(
        _p(V["usual"]),
        _p(V["why"], soft=True),
        rx.cond(V["reference"], _p(V["reference"])),
        _bar(),
        rx.el.table(_head(t["rec_col_date"], t["rec_col_then"], t["rec_col_now"], right=1),
                    rx.el.tbody(rx.foreach(V["dates"].to(list[dict[str, str]]), _date))),
        rx.el.p(rx.el.strong(V["result"]), role="status", style={"marginTop": "10px"}),
        rx.cond(V["law_2008"], _p(V["law_2008"], soft=True)),
        rx.cond(V["law_after"], _p(V["law_after"], soft=True)),
        rx.cond(V["has_options"], rx.el.details(
            rx.el.summary(t["rec_other_cases"]),
            _p(t["rec_other_note"], soft=True),
            rx.hstack(rx.foreach(V["options"].to(list[dict[str, rx.Var]]), _option), spacing="2", wrap="wrap"),
            class_name="rec-more")),
        rx.el.details(
            rx.el.summary(t["rec_ask"]),
            rx.el.ul(*[rx.el.li(t[f"rec_ask_{i}"]) for i in range(1, 7)]),
            class_name="rec-more"),
    )


def _date(r) -> rx.Component:
    return rx.el.tr(rx.el.td(r["what"]), rx.el.td(r["then"], class_name="rec-n"), rx.el.td(r["now"], class_name="rec-n"))


def _kind(r) -> rx.Component:
    return rx.el.tr(
        rx.el.td(rx.hstack(rx.box(width="16px", height="16px", background=r["color"], border="1px solid var(--gray-8)",
                                  border_radius="3px", flex_shrink="0", margin_top="3px"),
                           rx.el.span(r["name"]), spacing="2", align="start")),
        rx.el.td(r["squares"], class_name="rec-n rec-mid"), rx.el.td(r["ha"], class_name="rec-n"))


def _step(s) -> rx.Component:
    return rx.el.tr(rx.el.td(s["years"], white_space="nowrap"), rx.el.td(s["what"]), rx.el.td(s["ha"], class_name="rec-n"))


def _head(*names, right: int) -> rx.Component:
    return rx.el.thead(rx.el.tr(*[rx.el.th(n, scope="col", class_name=("rec-n" if i >= right else "")
                                           + (" rec-mid" if i < len(names) - 1 else ""))
                                  for i, n in enumerate(names)]))


def _plant(r) -> rx.Component:
    return rx.el.tr(rx.el.td(rx.el.i(r["name"]), rx.cond(r["common"], rx.el.span(" ", r["common"], class_name="rec-soft"))),
                    rx.el.td(r["records"], class_name="rec-n"))


def _species_table(title, rows) -> rx.Component:
    rows = rows.to(list[dict[str, str]])
    return rx.cond(rows.length() > 0, rx.fragment(
        rx.el.h3(title),
        rx.el.table(_head(S.tr["rec_sp_col_name"], S.tr["rec_sp_col_records"], right=1),
                    rx.el.tbody(rx.foreach(rows, _plant)))))


def _species() -> rx.Component:
    t, d = S.tr, S.recover_species_view
    return rx.fragment(
        announce(
            rx.cond(S.recover_species_busy, rx.hstack(rx.spinner(), rx.text(t["rec_sp_busy"]), align="center")),
            rx.cond(S.recover_species_problem, rx.vstack(
                _p(t["rec_sp_failed"]),
                rx.button(t["rec_retry"], on_click=S.run_recover_species, variant="soft", color_scheme=ACCENT))),
        ),
        rx.cond(d.contains("where"), fold(
            _p(d["where"]),
            rx.cond(d["open"], _p(d["open"])),
            rx.cond(d["none"], _p(t["rec_sp_none"])),
            _species_table(t["rec_sp_tree"], d["tree"]),
            _species_table(t["rec_sp_small"], d["small"]),
            _species_table(t["rec_sp_animals"], d["animals"]),
            rx.cond(d["animals"].to(list[dict[str, str]]).length() > 0, _p(t["rec_sp_animals_note"], soft=True)),
            _p(t["rec_sp_note"], soft=True),
        )),
    )


def _opacity(label, name: str, start: int) -> rx.Component:
    """Changed in the browser alone, so the picture follows the finger. Both copies of the box agree."""
    return rx.el.label(
        rx.el.span(label),
        rx.el.input(type="range", min=10, max=100, step=5, default_value=start, class_name=f"rec-range-{name}",
                    on_change=lambda v: rx.run_script(
                        f"document.documentElement.style.setProperty('--rec-{name}', {v.to(str)} / 100)")),
        style={"display": "block"})


def _layers(group: str) -> rx.Component:
    """What the map shows. ``group`` names the radio buttons, because a phone has them in the panel."""
    t, d = S.tr, S.recover_image_view

    def pick(key: str) -> rx.Component:
        return rx.el.label(
            rx.el.input(type="radio", name=group, value=key or "none", checked=S.recover_image == key,
                        on_change=lambda _v: S.set_recover_image(key), disabled=~S.has_imovel),
            rx.el.span(t["rec_img_" + (key or "none")]), class_name="rec-pick")

    return rx.box(
        rx.el.h3(t["rec_lay_squares"], style={"marginTop": "4px"}),
        labelled_switch(t["rec_lay_show_squares"], checked=S.recover_squares, on_change=S.toggle_recover_squares),
        rx.box(_opacity(t["rec_lay_opacity"], "squares", 80), display=rx.cond(S.recover_squares, "block", "none")),
        rx.box(labelled_switch(t["rec_lay_springs"], checked=S.recover_springs, on_change=S.toggle_recover_springs)),
        rx.box(labelled_switch(t["layers_car_wms"], checked=S.show_car_layer, on_change=S.toggle_car_layer)),
        rx.el.h3(t["rec_lay_images"]),
        rx.el.p(t["rec_lay_near"], class_name="rec-soft"),
        rx.el.div(pick(""), *[pick(k) for k in IMAGES], role="radiogroup", aria_label=t["rec_lay_images"]),
        announce(
            rx.cond(d["busy"].to(bool), rx.hstack(rx.spinner(size="1"), rx.text(t["layers_loading"], size="2"),
                                                  align="center")),
            rx.cond(S.recover_image_failed, rx.text(t["rec_img_failed"], size="2")),
            rx.cond(d["text"], rx.text(d["text"], size="2"))),
        rx.foreach(d["colors"].to(list[dict[str, str]]), lambda c: rx.hstack(
            rx.box(width="14px", height="14px", background=c["color"], border="1px solid var(--gray-8)",
                   border_radius="3px", flex_shrink="0"), rx.text(c["name"], size="2"), spacing="2", align="center")),
        rx.box(_opacity(t["rec_lay_image_opacity"], "image", 100), display=rx.cond(S.recover_image != "", "block", "none")),
        rx.el.h3(t["layers_basemap"]),
        rx.select.root(
            rx.select.trigger(width="100%", aria_label=t["layers_basemap"]),
            rx.select.content(*[rx.select.item(by_lang({"pt": c["label_pt"], "en": c["label_en"]}, S.lang), value=k)
                                for k, c in BASEMAPS.items()]),
            value=S.recover_basemap, on_change=S.set_basemap, size="2"),
        class_name="rec-layers",
    )


def _files() -> rx.Component:
    t = S.tr
    return rx.box(
        rx.hstack(
            rx.button(rx.icon("file-text", size=14), t["report_pdf_button"], on_click=S.download_recover("pdf"),
                      disabled=S.recover_file_busy, size="2", color_scheme=ACCENT),
            rx.button(rx.icon("file-code", size=14), t["report_html_button"], on_click=S.download_recover("html"),
                      disabled=S.recover_file_busy, size="2", variant="soft", color_scheme=ACCENT),
            spacing="2", margin_top="12px"),
        announce(
            rx.cond(S.recover_file_busy, rx.hstack(rx.spinner(size="1"), rx.text(t["rec_pdf_busy"], size="2"),
                                                   align="center", margin_top="6px")),
            rx.cond(S.recover_file_problem, _p(t["rec_pdf_failed"]))),
    )


def _results() -> rx.Component:
    """The same folding areas as the main page's side panel (components/fold.py)."""
    t = S.tr
    real = S.imovel["kind"] != "square"
    steps = V["steps"].to(list[dict[str, str]])
    return rx.fragment(
        _files(),
        area(t["rec_h_native"], "trees",
             rx.box(_p(V["native"]), _p(V["native_2008"]), _p(V["change"]), rx.cond(V["small"], _p(t["rec_small"], soft=True)),
                    rx.cond(real, rx.fragment(), _p(t["rec_square"])))),
        rx.cond(real, area(t["rec_h_reserve"], "scale", rx.box(_reserve()))),
        area(t["rec_h_order"], "list-ordered", rx.box(
            _p(t["rec_order_note"], soft=True),
            rx.el.table(_head(t["rec_col_kind"], t["rec_col_squares"], t["rec_col_ha"], right=1),
                        rx.el.tbody(rx.foreach(V["kinds"].to(list[dict[str, str]]), _kind))))),
        area(t["rec_h_protect"], "droplets", rx.box(
            _p(V["springs"]), _p(V["rivers"]), rx.cond(V["strip"], _p(V["strip"])),
            rx.cond(V["strip_2008"], _p(V["strip_2008"])), _p(V["steep"]),
            _p(V["protect_note"], soft=True))),
        area(t["rec_h_species"], "bird", rx.box(_species())),
        rx.cond(real & (steps.length() > 0), area(t["rec_h_steps"], "calendar", rx.box(
            _p(V["steps_note"], soft=True),
            rx.el.table(_head(t["rec_col_years"], t["rec_col_what"], t["rec_col_ha"], right=2),
                        rx.el.tbody(rx.foreach(steps, _step)))))),
        rx.cond(real, area(t["rec_h_cra"], "file-badge", rx.box(
            rx.cond(V["above"].to(bool), rx.fragment(_p(t["rec_cra_above"]), _p(V["compare"])), _p(t["rec_cra_below"])),
            rx.el.ul(*[rx.el.li(t[f"rec_cra_{i}"]) for i in (1, 2, 3)])))),
        area(t["rec_h_sources"], "database", rx.box(
            _p(t["rec_sources"], soft=True),
            rx.el.p(rx.link(t["rec_law"], is_external=True, href=LAW_URL)))),
    )


def _panel() -> rx.Component:
    t = S.tr
    return rx.el.section(
        rx.el.h1(t["rec_title"]),
        rx.cond(S.has_imovel, rx.el.p(rx.cond(S.imovel["municipio"], f"{S.imovel['municipio']} / {S.imovel['uf']}", t["square_title"]))),
        rx.box(rx.text(t["rec_notice"], size="2"), padding="8px 10px", margin="6px 0 10px", border=BORDER,
               border_left="4px solid var(--amber-9)", border_radius="var(--radius-2)"),
        rx.cond(S.has_imovel, rx.link(t["rec_back"], href=S.analysis_href), _p(t["rec_choose"])),
        rx.box(area(t["map_layers_title"], "layers", _layers("rec-image-panel"), start_open=False), class_name="rec-phone"),
        rx.box(candidate_chooser(), display=["block", "block", "none", "none"]),
        rx.cond(S.has_imovel, rx.fragment(), search_panel()),
        announce(
            rx.cond(S.recover_busy, rx.hstack(rx.spinner(), rx.text(t["rec_busy"]), align="center", margin_top="14px")),
            rx.cond(S.recover_problem == "large", _p(t["rec_large"])),
            rx.cond(S.recover_problem == "failed", rx.vstack(
                _p(t["rec_failed"]), rx.button(t["rec_retry"], on_click=S.retry_recover, variant="soft", color_scheme=ACCENT))),
        ),
        rx.cond(V.contains("native"), _results()),
        class_name="rec-panel", aria_label=t["rec_title"], tab_index=0,
    )


def recuperar() -> rx.Component:
    return rx.vstack(
        rx.el.style(CSS),
        skip_link(S.lang), page_language(S.lang), place_script(),
        header(recover=True),
        rx.box(
            rx.box(
                leaflet_map(
                    id="camposcope-recover-map", center=S.recover_center, zoom=S.recover_zoom,
                    custom_attrs={"role": "region", "aria-label": by_lang(MAP_LABEL, S.lang)},
                    layers=S.recover_layers, overlays=S.recover_overlays, fit_bounds=S.recover_fit,
                    on_map_click=S.select_at_point, width="100%", height="100%"),
                map_layers(_layers("rec-image-map"), top="12px"),
                candidate_chooser(on_map=True),
                class_name=rx.cond(S.recover_squares, "rec-map", "rec-map rec-no-squares"),
            ),
            _panel(),
            class_name="rec-main", role="main", id=MAIN_ID, tab_index=-1,
        ),
        width="100vw", height="100vh", spacing="0", overflow="hidden",
    )
