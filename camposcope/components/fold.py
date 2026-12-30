"""The side panel's areas: each one opens and closes, and a long one shows its first lines.

Two browser-only controls, so neither waits for the server:

* the title opens and closes the area (a native ``<details>``);
* a long area is cut after about 20 lines and fades; "Ver tudo" shows the rest.

The cut is applied by the script, never by the style sheet alone: without JavaScript everything
is visible. Nothing is hidden from a screen reader, and the area opens by itself when the keyboard
reaches a control inside the hidden part.
"""

from __future__ import annotations

import reflex as rx

from ..state import AppState
from .layout import ACCENT, MUTED, _info_icon

#: 20 lines of the check list (14 px text, 1.5 line height).
TWENTY_LINES = "420px"

CSS = """
.cs-area { width: 100%; border: 1px solid var(--gray-5); border-radius: var(--radius-3); margin-top: 10px;
  background: var(--color-panel-solid); }
.cs-area > summary, .cs-map-layers > summary { list-style: none; display: flex; align-items: center; gap: 8px;
  cursor: pointer; padding: 9px 12px; min-height: 28px; border-radius: var(--radius-3); }
.cs-area > summary::-webkit-details-marker, .cs-map-layers > summary::-webkit-details-marker { display: none; }
.cs-area > summary:hover, .cs-map-layers > summary:hover { background: var(--gray-3); }
.cs-area[open] > summary { border-bottom: 1px solid var(--gray-5); border-radius: var(--radius-3) var(--radius-3) 0 0; }
.cs-area h2 { font-size: 15px; font-weight: 700; line-height: 1.3; margin: 0; flex: 1; }
.cs-area-in { padding: 10px 12px; position: relative; }
.cs-chev { transition: transform 150ms ease; flex-shrink: 0; }
details[open] > summary .cs-chev { transform: rotate(180deg); }
.cs-fold[data-long]:not([data-full]) > .cs-fold-body { max-height: var(--cs-fold); overflow: hidden;
  -webkit-mask-image: linear-gradient(#000 calc(100% - 90px), transparent);
  mask-image: linear-gradient(#000 calc(100% - 90px), transparent); }
.cs-fold-more { display: none; }
.cs-fold[data-long] > .cs-fold-more { display: flex; align-items: center; justify-content: center; gap: 6px;
  width: 100%; min-height: 32px; margin-top: 6px; font-size: 14px; font-weight: 600; color: var(--accent-12);
  background: var(--accent-3); border: 0; border-radius: var(--radius-2); cursor: pointer; }
.cs-fold[data-long] > .cs-fold-more:hover { background: var(--accent-4); }
.cs-fold[data-full] .cs-when-cut, .cs-fold:not([data-full]) .cs-when-full { display: none; }
.cs-map-layers { position: absolute; left: 54px; z-index: 885; width: max-content; max-width: 270px;
  background: var(--color-panel-solid); border: 1px solid var(--gray-5); border-radius: var(--radius-3);
  box-shadow: 0 2px 8px rgba(0,0,0,.15); }
.cs-map-layers:focus-within { z-index: 995; }
.cs-map-layers > div { padding: 4px 12px 12px; width: 268px; overflow-y: auto;
  max-height: max(140px, calc(100vh - var(--cs-foot, 0px) - 190px)); }
@media (max-width: 767px) { .cs-map-layers { display: none; } }

/* Land cover: a third for the two ends of the series, two thirds for the years and their table. */
.cs-cover { container-type: inline-size; width: 100%; }
.cs-cover-grid { display: grid; grid-template-columns: minmax(0, 1fr); gap: 14px; }
@container (min-width: 860px) {
  .cs-cover-grid { grid-template-columns: minmax(0, 1fr) minmax(0, 2fr); gap: 10px 24px; }
  .cs-cover-grid > :nth-child(2) { padding-left: 25px; }
  .cs-cover-grid > :nth-child(4) { border-left: 1px solid var(--gray-5); padding-left: 24px; } }
"""

SCRIPT = """
(function () {
  if (window.__csFold) return;
  function parts(root) { return {body: root.querySelector(':scope > .cs-fold-body'),
                                 more: root.querySelector(':scope > .cs-fold-more')}; }
  function measure(root) {
    var p = parts(root); if (!p.body || !p.body.scrollHeight) return;
    var limit = parseFloat(getComputedStyle(root).getPropertyValue('--cs-fold')) || 420;
    // A few lines over the limit are shown, not hidden behind a button of the same size.
    if (p.body.scrollHeight > limit + 70) root.setAttribute('data-long', '1');
    else root.removeAttribute('data-long');
  }
  function show(root, full) {
    if (full) root.setAttribute('data-full', '1'); else root.removeAttribute('data-full');
    var p = parts(root); if (p.more) p.more.setAttribute('aria-expanded', full ? 'true' : 'false');
  }
  var watch = window.ResizeObserver && new ResizeObserver(function (list) {
    list.forEach(function (e) { var r = e.target.closest('.cs-fold'); if (r) measure(r); });
  });
  window.__csFold = function () {
    document.querySelectorAll('.cs-fold').forEach(function (root) {
      measure(root);
      var p = parts(root);
      if (watch && p.body && p.body.firstElementChild) watch.observe(p.body.firstElementChild);
    });
  };
  document.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('.cs-fold-more'); if (!b) return;
    var root = b.closest('.cs-fold'), full = !root.hasAttribute('data-full');
    show(root, full);
    if (!full) root.closest('.cs-area').scrollIntoView({block: 'nearest'});
  });
  document.addEventListener('focusin', function (e) {
    var body = e.target.closest && e.target.closest('.cs-fold-body'); if (!body) return;
    var root = body.parentElement;
    if (!root.hasAttribute('data-long') || root.hasAttribute('data-full')) return;
    if (e.target.getBoundingClientRect().bottom > body.getBoundingClientRect().bottom - 60) show(root, true);
  });
})();
"""


def fold(*children, lines: str = TWENTY_LINES, tr=None) -> rx.Component:
    """The first lines, fading, and a button for the rest. Short content has no button."""
    tr = AppState.tr if tr is None else tr          # the Canada page passes its own table
    return rx.el.div(
        rx.el.div(rx.el.div(*children), class_name="cs-fold-body"),
        rx.el.button(
            rx.el.span(tr["fold_more"], class_name="cs-when-cut"),
            rx.el.span(tr["fold_less"], class_name="cs-when-full"),
            type="button", class_name="cs-fold-more", aria_expanded="false",
        ),
        class_name="cs-fold", style={"--cs-fold": lines},
        on_mount=rx.call_script("window.__csFold && window.__csFold()"),
    )


def _summary(title, icon: str, heading) -> rx.Component:
    return rx.el.summary(
        rx.icon(icon, size=16, color=f"var(--{ACCENT}-11)", flex_shrink="0", aria_hidden="true"),
        heading,
        rx.icon("chevron-down", size=16, color=MUTED, class_name="cs-chev", aria_hidden="true"),
    )


def area(title, icon: str, *children, info=None, title_id: str = "", start_open: bool = True, **props) -> rx.Component:
    """One area of the side panel, open at first unless told otherwise."""
    heading = rx.el.h2(title, id=title_id) if title_id else rx.el.h2(title)
    return rx.el.details(
        _summary(title, icon, heading),
        rx.el.div(
            *([rx.box(_info_icon(info), position="absolute", top="8px", right="12px")] if info is not None else []),
            rx.vstack(*children, spacing="2", width="100%", align_items="stretch"),
            class_name="cs-area-in"),
        open=start_open, class_name="cs-area", **props,
    )


def map_layers(*children, top, tr=None) -> rx.Component:
    """The layers, over the map. On a phone they stay in the sheet: the map has no room."""
    title = (AppState.tr if tr is None else tr)["map_layers_title"]
    return rx.el.details(
        _summary(title, "layers", rx.el.span(title, style={"fontSize": "14px", "fontWeight": "600", "flex": "1"})),
        rx.el.div(*children),
        class_name="cs-map-layers", top=top,
    )


__all__ = ["CSS", "SCRIPT", "area", "fold", "map_layers"]
