"""What makes both pages usable without a mouse, without a colour screen and with a screen reader.

The target is WCAG 2.2 level AA, which eMAG builds on. The rules that hold everywhere are in
:data:`CSS`, loaded once in the page head, so they reach the files shared with the other platforms
too; the small components below replace patterns that only a mouse could use.
"""

from __future__ import annotations

import reflex as rx

#: White on Radix's own step 9 of these greens is 3.0:1. These are the first shades that pass 4.5:1.
_SOLID = {"grass": ("#2a7e3b", "#236b32"), "jade": ("#1d7a5b", "#17664c")}

CSS = """
/* Read by a screen reader, not drawn. The nearest positioned ancestor must be small. */
.cs-sr-only { position: absolute; width: 1px; height: 1px; margin: -1px; padding: 0; overflow: hidden;
  clip-path: inset(50%); white-space: nowrap; border: 0; }
/* The title has no room on a phone, but the page still needs its heading. */
@media (max-width: 767px) { .cs-title { position: absolute !important; width: 1px !important; height: 1px !important;
  overflow: hidden !important; clip-path: inset(50%); } }

.radix-themes { """ + " ".join(
    f"--{name}-9: {nine} !important; --{name}-10: {ten} !important;" for name, (nine, ten) in _SOLID.items()) + """ }
.rt-Button.rt-variant-soft, .rt-IconButton.rt-variant-soft { color: var(--accent-12) !important; }
.rt-Button.rt-variant-solid[data-accent-color=gray] { background-color: var(--gray-12) !important; }

/* Where the keyboard is. Dark inside, light outside: it shows on the map and on white. */
:focus-visible { outline: 3px solid #0b57d0 !important; outline-offset: 2px !important;
  box-shadow: 0 0 0 2px #fff !important; }
[role=slider]:focus-visible, [role=tab]:focus-visible, .leaflet-container:focus-visible {
  outline-offset: -3px !important; }

/* A switch is drawn 16 px high; what a finger can hit is 28. */
.rt-SwitchRoot { position: relative; }
.rt-SwitchRoot::after { content: ""; position: absolute; inset: -6px -4px; }

.cs-skip { position: fixed; top: 6px; left: 6px; z-index: 5000; padding: 10px 16px; border-radius: 6px;
  background: #fff; color: #14361f; font-weight: 600; transform: translateY(-200%); }
.cs-skip:focus { transform: none; }

.cs-row { display: block; width: 100%; padding: 8px; text-align: left; font: inherit; color: inherit;
  background: transparent; border: 1px solid var(--gray-8); border-radius: var(--radius-2); cursor: pointer; }
.cs-row:hover { background: var(--gray-3); }
.cs-plain { font: inherit; color: inherit; background: none; border: 0; padding: 0; cursor: pointer; }

/* The walkthrough (reportagem/kit.css is shared with the other platforms, so these stay here). */
#rp-raiz a:not(nav a) { text-decoration: underline !important; }
@media (prefers-color-scheme: light) { :root:not([data-theme=dark]) #rp-raiz { --rp-estimado: #8a5600 !important; } }
.rp-moldura { --pg-tinta3: #55645c !important; }
.pg-b:not(.aceso) { color: #55645c !important; }

/* Nothing holding the keyboard is behind something else. */
.cs-legend:focus-within { z-index: 995 !important; }
.leaflet-bottom { bottom: min(var(--cs-foot, 0px), 45vh) !important; }

[role=banner] { padding: 6px 12px; }

/* 320 px wide is also a 1280 px screen at 400%. */
@media (max-width: 379px) {
  [role=banner] { flex-wrap: wrap; row-gap: 4px; }
  .cs-share { top: 66px !important; } }

@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { animation-duration: .01ms !important; animation-iteration-count: 1 !important;
    transition-duration: .01ms !important; scroll-behavior: auto !important; } }
"""

MAIN_ID = "conteudo"
SKIP = {"pt": "Pular para o conteúdo", "en": "Skip to the content"}
MAP_LABEL = {
    "pt": "Mapa. As setas movem, + e − aproximam e afastam. Para escolher um imóvel sem o mapa, use a busca.",
    "en": "Map. The arrow keys move it, + and − zoom. To choose a property without the map, use the search.",
}


def by_lang(table, language):
    return rx.cond(language == "pt", table["pt"], table["en"])


def mark_language(code: str) -> rx.Component:
    return rx.el.span(key=f"lang-{code}", hidden=True, aria_hidden="true",
                      on_mount=rx.call_script(f"document.documentElement.lang='{code}'"))


def page_language(language) -> rx.Component:
    """Keeps ``<html lang>`` on the language being shown, so a screen reader uses the right voice.
    Each branch is a new element, so changing the language mounts it and runs its script."""
    return rx.cond(language == "pt", mark_language("pt-BR"), mark_language("en"))


def skip_link(language) -> rx.Component:
    return rx.el.a(by_lang(SKIP, language), href=f"#{MAIN_ID}", class_name="cs-skip",
                   # The address bar carries the property, so the jump leaves no "#" in it.
                   on_click=rx.call_script(f"document.getElementById('{MAIN_ID}').focus()").prevent_default)


def row_button(*children, on_click) -> rx.Component:
    """A result to choose: a real button, so Tab reaches it and Enter chooses it."""
    return rx.el.button(
        rx.vstack(*children, spacing="1", align_items="start", width="100%"),
        type="button", on_click=on_click, class_name="cs-row",
    )


def labelled_switch(label, *, size: str = "1", color: str = "inherit", **switch) -> rx.Component:
    """A switch and its words in one label: the words name it, and pressing them turns it."""
    return rx.el.label(
        rx.switch(size=size, **switch),
        rx.text(label, size=size, color=color, as_="span"),
        style={"display": "inline-flex", "alignItems": "center", "gap": "8px", "cursor": "pointer",
               "minHeight": "24px"},
    )


def announce(*children, urgent: bool = False) -> rx.Component:
    """What changes in here is read aloud. It has to be on the page before the change."""
    return rx.box(*children, role="alert" if urgent else "status", width="100%")


#: For a box that scrolls: the keyboard can reach it and scroll it with the arrows.
def scrollable(label) -> dict:
    return {"tab_index": 0, "role": "region", "aria_label": label}
