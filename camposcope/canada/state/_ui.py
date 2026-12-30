"""UI chrome state: language, panel visibility, header dialogs.

The Canada-page counterpart of ``camposcope/state/_ui.py``. Same shape as
Naturametrics' ``canada/state/_ui.py``, which this project's CLAUDE.md documents
as the pattern to follow: ``?lang=`` carries the language between the two pages
of this app, and the default here is English rather than the app-wide
Portuguese, because the ACI/VLCE2/NTEMS vocabulary is English-sourced the way
the CAR's is Portuguese-sourced.
"""

from __future__ import annotations

import reflex as rx

from ...components.lang_pref import detect_language_event, store_script
from ..config.settings import DEFAULT_LANGUAGE, SUPPORTED_LANGUAGES
from ..translations import get_translations


class CanadaUIMixin(rx.State, mixin=True):
    """Presentation state with no analytical meaning."""

    language: str = DEFAULT_LANGUAGE

    #: Mobile overlay drawer only; the desktop sidebar is always visible.
    #: Starts open, matching the Brazil page — a first-time visitor lands on
    #: the search/parcel panel, not a bare map with no visible way in.
    sidebar_open: bool = True

    results_tab: str = "cobertura"

    #: The on-map legend collapsed to just its header — see the Brazil page's
    #: own ``state/_ui.py`` for why the default is decided in the browser
    #: rather than here.
    legend_open: bool = True
    _viewport_adopted: bool = False

    #: The header's dialogs, fully controlled — Dialog.Close's Radix "asChild"
    #: prop-cloning never reaches a button Reflex has extracted into its own
    #: standalone helper component (same trap ``camposcope/state/_ui.py``
    #: documents), so the close buttons drive this state directly instead.
    help_open: bool = False
    cite_open: bool = False
    export_open: bool = False

    #: One transient message, for anything that is not its own dedicated error
    #: field — same role as the Brazil page's ``toast``.
    toast: str = ""

    def set_language(self, lang: str | list[str]):
        raw = lang[0] if isinstance(lang, (list, tuple)) and lang else lang
        if raw in SUPPORTED_LANGUAGES:
            self.language = raw
            return [rx.call_script(store_script(raw)), self.__class__.write_address]

    def detect_language(self):
        """On load: the language this page opens in (see components/lang_pref.py)."""
        return detect_language_event(type(self), SUPPORTED_LANGUAGES)

    def apply_detected_language(self, lang: str):
        if lang in SUPPORTED_LANGUAGES:
            self.language = lang

    def adopt_lang_param(self) -> None:
        """Honour ``?lang=`` on page load.

        Absent or unrecognised, the page keeps its own English default rather
        than the app-wide Portuguese one — arriving bare at ``/canada`` reads
        as English, exactly as arriving bare at ``/`` reads as Portuguese.
        """
        requested = (self.router.page.params or {}).get("lang")
        if requested in SUPPORTED_LANGUAGES:
            self.language = requested

    def toggle_sidebar(self) -> None:
        self.sidebar_open = not self.sidebar_open

    def toggle_legend(self) -> None:
        self.legend_open = not self.legend_open

    def adopt_viewport(self, narrow: bool) -> None:
        """Collapse the legend on a phone, once per session — the Brazil
        page's ``state/_ui.py::adopt_viewport``, ported. Only ever collapses,
        so it can never fight a user who opened the legend themselves."""
        if self._viewport_adopted:
            return
        self._viewport_adopted = True
        if narrow:
            self.legend_open = False

    def set_results_tab(self, tab: str) -> None:
        self.results_tab = tab
        return self.__class__.mint_analysis_layer

    def set_help_open(self, value: bool) -> None:
        self.help_open = value

    #: "1" once this browser dismissed the quick-start card — browser storage,
    #: a per-viewer convenience (see the Brazil page's ``UIMixin``). Its own
    #: key: the Canada card says different things and deserves its own first
    #: read.
    quickstart_seen: str = rx.SessionStorage("", name="camposcope_quickstart_ca_v1")

    #: Opened by a link to a parcel or a place — see the Brazil page.
    link_opened: bool = False

    @rx.var
    def show_quickstart(self) -> bool:
        return self.quickstart_seen != "1" and not self.link_opened

    def dismiss_quickstart(self) -> None:
        self.quickstart_seen = "1"

    def open_full_howto(self) -> None:
        self.quickstart_seen = "1"
        self.help_open = True

    def reset_quickstart(self) -> None:
        self.quickstart_seen = ""
        self.link_opened = False
        self.help_open = False

    def set_cite_open(self, value: bool) -> None:
        self.cite_open = value

    def set_export_open(self, value: bool) -> None:
        self.export_open = value

    def dismiss_toast(self) -> None:
        self.toast = ""

    @rx.var(cache=True)
    def tr(self) -> dict[str, str]:
        return get_translations(self.language)

    @rx.var
    def brazil_href(self) -> str:
        """Link back to the Brazil page, carrying the current language."""
        return f"/?lang={self.language}"
