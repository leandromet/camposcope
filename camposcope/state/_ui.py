"""Panels, tabs, language and toasts."""

from __future__ import annotations

from typing import Dict

import reflex as rx

from ..translations import get_translations


class UIMixin(rx.State, mixin=True):
    """Everything about what is on screen and in which language."""

    lang: str = "pt"
    sidebar_open: bool = True
    results_tab: str = "cobertura"
    #: The on-map legend (components/map_legend.py) collapsed to just its
    #: header. Open by default; `adopt_viewport` below closes it on a narrow
    #: screen before the first paint the user sees.
    legend_open: bool = True
    #: Whether `adopt_viewport` has already run for this session. The legend
    #: is conditionally rendered (it appears with the first selected
    #: property), so its `on_mount` fires again on every remount — without
    #: this guard a phone user who opened the legend would have it snap shut
    #: again the next time it re-rendered.
    _viewport_adopted: bool = False
    #: One transient message. Cadastral and Earth Engine failures each render in
    #: their own place (doc/08-ui-ux.md §6); this is for everything else.
    toast: str = ""
    #: The header's "Como usar" dialog — controlled, because the quick-start
    #: card opens it, and because Dialog.Close's asChild cloning never reaches
    #: a button Reflex has extracted into its own component (see
    #: naturametrics/components/help.py for the trace).
    help_open: bool = False
    #: "1" once this browser dismissed the quick-start card. Browser storage,
    #: not state: it is a per-viewer convenience that has to survive a reload
    #: and must never follow a user to someone else's screen.
    quickstart_seen: str = rx.SessionStorage("", name="camposcope_quickstart_br_v1")

    #: The page was opened by a link to a property or a place: the card would
    #: only stand in front of it. The help button still brings it back.
    link_opened: bool = False

    @rx.var
    def show_quickstart(self) -> bool:
        return self.quickstart_seen != "1" and not self.link_opened

    @rx.event
    def set_help_open(self, value: bool) -> None:
        self.help_open = value

    @rx.event
    def dismiss_quickstart(self) -> None:
        self.quickstart_seen = "1"

    @rx.event
    def open_full_howto(self) -> None:
        """The quick-start card's last line: hand over to the full guide."""
        self.quickstart_seen = "1"
        self.help_open = True

    @rx.event
    def reset_quickstart(self) -> None:
        """From the full guide's footer — bring the card back."""
        self.quickstart_seen = ""
        self.link_opened = False
        self.help_open = False

    @rx.var(cache=True)
    def tr(self) -> Dict[str, str]:
        """Static UI text for the current language — every component reads
        labels/buttons/captions through this rather than hardcoding Portuguese
        (translations/__init__.py explains what deliberately stays OUT of this
        table: cadastral fields, dataset vocabulary, zone labels)."""
        return get_translations(self.lang)

    @rx.event
    def set_lang(self, lang: str | list[str]):
        # rx.segmented_control passes `str | list[str]`: its multi-select mode
        # sends a list. Accepting both is what keeps this a compile-time-valid
        # handler — a signature mismatch here kills the backend worker while the
        # frontend keeps serving (see tests/test_app_builds.py).
        value = lang[0] if isinstance(lang, list) else lang
        self.lang = "en" if value == "en" else "pt"
        return self.__class__.write_address

    @rx.event
    def set_results_tab(self, tab: str) -> None:
        self.results_tab = tab
        # Show the map layer this tab is about (doc/08-ui-ux.md §1) — a no-op
        # via LayersMixin.mint_analysis_layer if nothing is selected yet, or
        # if that tab's layer is already cached from an earlier visit.
        return self.__class__.mint_analysis_layer

    @rx.event
    def toggle_sidebar(self) -> None:
        self.sidebar_open = not self.sidebar_open

    @rx.event
    def toggle_legend(self) -> None:
        self.legend_open = not self.legend_open

    @rx.event
    def adopt_viewport(self, narrow: bool) -> None:
        """Collapse the legend on a phone, once per session.

        The default has to differ by screen size — on a desktop map the legend
        is a small box in a large corner, on a phone it is a slab over a third
        of the only map there is — and a Reflex state default is a single
        Python value that knows nothing about the client. Radix's `display`
        breakpoints cannot express it either: this is one boolean feeding
        `rx.cond`, not two variants to show and hide. So the viewport is asked
        once, from the browser, via `rx.call_script(..., callback=...)` — see
        `components/map_legend.py::map_legend`.

        Only ever collapses. A wide viewport leaves the default alone, so
        this can never fight a user who opened the legend themselves.
        """
        if self._viewport_adopted:
            return
        self._viewport_adopted = True
        if narrow:
            self.legend_open = False

    @rx.event
    def dismiss_toast(self) -> None:
        self.toast = ""

    @rx.event
    def adopt_lang_param(self) -> None:
        """Honour ``?lang=en`` on load."""
        value = self.router.url.query_parameters.get("lang", "")
        if value in ("pt", "en"):
            self.lang = value

    @rx.var
    def canada_href(self) -> str:
        """Link to the Canada page, carrying the current language — the
        counterpart of ``canada/state/_ui.py::CanadaUIMixin.brazil_href``."""
        return f"/canada?lang={self.lang}"
