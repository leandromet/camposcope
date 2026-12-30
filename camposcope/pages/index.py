"""The map + analysis workspace. v1 is one page (doc/08-ui-ux.md §1)."""

from __future__ import annotations

import reflex as rx

from ..components.accessible import MAP_LABEL, MAIN_ID, by_lang, labelled_switch, page_language, skip_link
from ..components.cadastro import cadastral_card, zones_panel
from ..components.checklist import checklist_card
from ..components.fold import map_layers
from ..components.layout import ACCENT, BORDER, MUTED, _info_icon, header
from ..components.map.leaflet_map import leaflet_map
from ..components.map_legend import map_legend
from ..components.place_link import place_script
from ..components.quickstart import quickstart_card
from ..components.results import results_panel
from ..components.scenes import scene_caption
from ..components.search import candidate_chooser, municipio_browser, search_panel
from ..components.share import BADGE_CLEARANCE, share_button
from ..config.datasets import ALL_BASEMAPS, TERRITORIOS
from ..state import AppState

#: Drag-to-resize, shared by the desktop results drawer and the mobile
#: bottom sheet. Deliberately pure client-side DOM manipulation, not a
#: Python event per pixel of pointer movement — a state round trip over the
#: WebSocket for every `pointermove` would be visibly laggy, and the dragged
#: height is a per-viewer convenience, not data anything else needs to know
#: about.
#:
#: **Pointer Events, not mouse events.** The original version listened for
#: `mousedown`/`mousemove`/`mouseup` only, which meant the drag handle simply
#: did not respond to touch at all — confirmed live on a phone-sized
#: viewport via CDP. Pointer Events unify mouse/touch/pen behind one API and
#: support `setPointerCapture`, which a fast finger-drag actually needs:
#: without it, intermediate `pointermove` events can land on whatever
#: element the finger is currently over rather than staying with the handle.
#:
#: **Event DELEGATION on `document`**, not a direct listener on the handle
#: element. The first version attached listeners to the specific handle DOM
#: node via a MutationObserver, which broke: the drawer this handle belongs
#: to is conditionally rendered, so React tears down and recreates that node
#: on state changes far more often than expected, silently orphaning the
#: listeners each time. Delegating to `document` and looking the handle up
#: by ID *inside* the event callback means there is nothing to re-attach —
#: whichever node currently has that ID is found fresh on every event.
#:
#: **One script, two drawers, one behavioural difference.** Which drawer a
#: drag targets, and whether it snaps on release, is read from the handle's
#: own `data-drawer-handle`/`data-snap` attributes rather than hard-coded
#: here — see `_drag_handle()`. The desktop results drawer keeps its
#: original free-drag feel (`data-snap="free"`, unchanged behaviour, just
#: touch-capable now as a side effect of sharing this script). Only the
#: mobile sheet (`data-snap="snap"`) gets the new three-stop snap points —
#: desktop is deliberately not changed by this redesign.
_SHEET_SCRIPT = """
(function () {
  if (window._csSheetInit) return;
  window._csSheetInit = true;

  var dragging = false, pointerId = null, startY = 0, startHeight = 0;
  var drawerEl = null, snapMode = 'free', movedFar = false;
  // How far a pointer has to travel before this counts as a drag rather
  // than a tap — real device touch reported here: dragging worked fine
  // with a mouse in a desktop mobile-emulator, but not with an actual
  // finger on a phone (touch pointer events fire less reliable/consistent
  // `pointermove` sequences than a mouse does on some Android browsers),
  // so a plain tap is now the primary, reliable way to open/close the
  // mobile SHEET specifically — see `tapTarget()`/the `end()` handler
  // below. The desktop results drawer (`snapMode === 'free'`) is
  // untouched: mouse dragging already works fine there, and free-drag has
  // no fixed "30%/70%" targets to toggle between.
  var TAP_SLOP_PX = 6;

  function snapPoints() {
    // peek / half / full — see components/layout.py's docstring for why
    // these three and not a free-form height on the mobile sheet.
    return [80, window.innerHeight * 0.45, window.innerHeight * 0.75];
  }

  // The two-state toggle a plain tap on the mobile sheet moves between:
  // 30% / 70% of the viewport, whichever is on the other side of "roughly
  // expanded" from where the sheet is right now (so tapping from peek —
  // well under both — opens to 70%, and tapping again collapses to 30%).
  function tapTarget(height) {
    var lo = window.innerHeight * 0.30, hi = window.innerHeight * 0.70;
    return height > (lo + hi) / 2 ? lo : hi;
  }

  function nearest(height, points) {
    var best = points[0], bestDist = Math.abs(height - points[0]);
    for (var i = 1; i < points.length; i++) {
      var d = Math.abs(height - points[i]);
      if (d < bestDist) { best = points[i]; bestDist = d; }
    }
    return best;
  }

  function settle(el, target) {
    el.style.transition = 'height 200ms ease-out';
    el.style.height = target + 'px';
    el.style.maxHeight = target + 'px';
    window.setTimeout(function () { el.style.transition = ''; }, 220);
    updateTab(el, target);   // the height it is going to, not the one it is leaving
  }

  // The mobile sheet's handle is a coloured tab with a chevron, not the
  // plain bar the desktop drawer keeps — see _drag_handle()'s snap=True
  // branch. The chevron flips to point the way dragging would go: up while
  // still closer to peek ("drag up for more"), down once past it ("drag
  // down to collapse"). 160px sits well below every snap point but peek,
  // so it flips early rather than only right at the very top.
  function updateTab(el, target) {
    var height = target || el.offsetHeight;
    var tab = el.querySelector && el.querySelector('[data-sheet-tab]');
    if (!tab) return;
    var chevron = tab.querySelector('[data-chevron]');
    if (!chevron) return;
    var pts = snapPoints();
    var handle = tab.closest('[role=slider]');
    if (handle) handle.setAttribute('aria-valuenow', pts.indexOf(nearest(height, pts)) + 1);
    chevron.style.transform = height > 160 ? 'rotate(180deg)' : 'rotate(0deg)';
  }

  // Exposed so a Python event (selecting a property) can ask the sheet to
  // expand without needing to know anything about drag state — see
  // components/results.py's use of this from AppState. Snap-only: calling
  // it on the free-drag desktop drawer would be a behaviour change desktop
  // was never asked for, so it is a no-op there.
  window.__csSheetSnapTo = function (name) {
    var el = document.getElementById('mobile-sheet');
    if (!el) return;
    var pts = snapPoints();
    var target = name === 'full' ? pts[2] : name === 'peek' ? pts[0] : pts[1];
    // Never collapses an already-more-open sheet — a fresh selection should
    // reveal its own results, not interrupt someone already reading a
    // wider sheet by snapping it smaller.
    if (el.offsetHeight >= target) return;
    settle(el, target);
  };

  // state/_imovel.py calls this on every property selection, not just the
  // first — so a user who deliberately dragged the sheet down to peek for
  // more map, then picked a second or third property (browsing a município
  // list, say), had it forced back open to "half" every time, with no way
  // to keep the map-heavy view they had just chosen. Nudging the sheet open
  // only makes sense the first time, before anyone knows there is something
  // to see down there. `nudged` deliberately does not persist across a
  // reload — a fresh page load is a fresh "first time".
  var nudged = false;
  window.__csSheetNudgeOpen = function () {
    if (nudged) return;
    nudged = true;
    window.__csSheetSnapTo('half');
  };

  // The desktop results drawer's own resize button (components/results.py)
  // — free dragging its plain-bar handle already works, but that handle
  // reads as decoration rather than a control until someone already knows
  // to try it (the exact discoverability problem the mobile sheet's own
  // handle redesign fixed for the sheet). A button that steps through three
  // fixed heights needs no discovery at all.
  function resultsDrawerPoints() {
    return [window.innerHeight * 0.22, window.innerHeight * 0.42,
            window.innerHeight * 0.68];
  }
  window.__csResultsDrawerCycle = function () {
    var el = document.getElementById('results-drawer');
    if (!el) return;
    var pts = resultsDrawerPoints();
    var current = nearest(el.offsetHeight, pts);
    var idx = (pts.indexOf(current) + 1) % pts.length;
    settle(el, pts[idx]);
  };

  document.addEventListener('pointerdown', function (e) {
    var handle = e.target.closest && e.target.closest('[data-drawer-handle]');
    if (!handle) return;
    var drawerId = handle.getAttribute('data-drawer-handle');
    drawerEl = document.getElementById(drawerId);
    if (!drawerEl) return;
    snapMode = handle.getAttribute('data-snap') || 'free';
    dragging = true;
    movedFar = false;
    pointerId = e.pointerId;
    startY = e.clientY;
    startHeight = drawerEl.offsetHeight;
    try { handle.setPointerCapture(e.pointerId); } catch (err) { /* older browsers */ }
    document.body.style.userSelect = 'none';
  });

  document.addEventListener('pointermove', function (e) {
    if (!dragging || e.pointerId !== pointerId || !drawerEl) return;
    var delta = startY - e.clientY;
    if (Math.abs(delta) > TAP_SLOP_PX) movedFar = true;
    // Capped at 3/4 of the viewport, not more: past that the map itself
    // stops being useful as a map, and the whole point of a drawer/sheet
    // (over a separate results page) is that the map stays visible
    // alongside it.
    var next = Math.min(window.innerHeight * 0.75, Math.max(80, startHeight + delta));
    // height, not just maxHeight: neither drawer has an explicit height of
    // its own (only a maxHeight it starts with), so it sizes to its
    // *content* — a short tab's content stops growing well under the cap,
    // and the handle stops tracking the pointer right there, which reads
    // as "hit a limit" even though maxHeight is nowhere near it yet.
    // Setting height forces the box itself to the dragged size regardless
    // of how much content is in it.
    drawerEl.style.height = next + 'px';
    drawerEl.style.maxHeight = next + 'px';
    updateTab(drawerEl);
  });

  function end(e) {
    if (!dragging || e.pointerId !== pointerId || !drawerEl) return;
    dragging = false;
    document.body.style.userSelect = '';
    if (snapMode === 'snap') {
      // A plain tap (no meaningful movement): jump straight to whichever
      // of the 30%/70% targets isn't roughly where the sheet already is,
      // rather than the drag path's "snap to whichever of the 3 points is
      // nearest to wherever the finger let go" — there's nothing to be
      // "nearest to" when nothing was dragged.
      settle(drawerEl, movedFar
        ? nearest(drawerEl.offsetHeight, snapPoints())
        : tapTarget(startHeight));
    }
    drawerEl = null;
  }
  document.addEventListener('pointerup', end);
  document.addEventListener('pointercancel', end);

  // Keyboard access, mobile sheet only (its handle is the one focusable
  // element and the one carrying data-snap="snap") — Up/Down step directly
  // between the three stops rather than pixel-by-pixel, which is the
  // natural keyboard mapping for a 3-stop control and reuses the same
  // nearest()/settle() the pointer path already has.
  document.addEventListener('keydown', function (e) {
    var toggles = e.key === 'Enter' || e.key === ' ';
    if (e.key !== 'ArrowUp' && e.key !== 'ArrowDown' && !toggles) return;
    var active = document.activeElement;
    var handle = active && active.closest &&
      active.closest('[data-drawer-handle][data-snap="snap"]');
    if (!handle) return;
    var drawer = document.getElementById(handle.getAttribute('data-drawer-handle'));
    if (!drawer) return;
    var pts = snapPoints();
    var idx = pts.indexOf(nearest(drawer.offsetHeight, pts));
    idx = e.key === 'ArrowUp' ? Math.min(pts.length - 1, idx + 1) : Math.max(0, idx - 1);
    settle(drawer, toggles ? tapTarget(drawer.offsetHeight) : pts[idx]);
    e.preventDefault();
  });

  // Match the chevron to the sheet's own starting height (it opens at
  // "half", not "peek" — see _mobile_sheet()'s own docstring) rather than
  // waiting for the first drag to set it correctly.
  // The map's credits and scale stand above whichever panel covers its foot, so they can be
  // read, and a link reached by the keyboard is never behind it.
  if (window.ResizeObserver) {
    var foot = new ResizeObserver(function () {
      var tall = 0;
      ['results-drawer', 'mobile-sheet'].forEach(function (id) {
        var el = document.getElementById(id);
        if (el) tall = Math.max(tall, el.offsetHeight);
      });
      document.documentElement.style.setProperty('--cs-foot', tall + 'px');
    });
    ['results-drawer', 'mobile-sheet'].forEach(function (id) {
      var el = document.getElementById(id);
      if (el) foot.observe(el);
    });
  }

  var initial = document.getElementById('mobile-sheet');
  if (initial) updateTab(initial);
})();
"""


def _drag_handle(*, drawer_id: str, handle_id: str, snap: bool) -> rx.Component:
    """A drag target for `_SHEET_SCRIPT`. ``snap=True`` marks the mobile
    sheet's own handle: it gets the keyboard-slider treatment, the script's
    three-stop snap behaviour, and — unlike a plain grey bar, which turned
    out not to read as an interactive control at all — a solid,
    accent-coloured tab with a chevron that flips to show which way
    dragging goes (``_SHEET_SCRIPT``'s ``updateTab()``). It is now the
    sheet's only "open" affordance, replacing what used to be a separate
    header/FAB button. ``snap=False`` (the desktop results drawer) keeps
    the original plain-bar free-drag feel — same script, deliberately
    different data attribute, see the script's own docstring."""
    if snap:
        handle_content = rx.box(
            rx.icon("chevron-up", size=16, color="white",
                   custom_attrs={"data-chevron": "1"},
                   style={"transition": "transform 200ms ease"}),
            custom_attrs={"data-sheet-tab": "1"},
            display="flex", align_items="center", justify_content="center",
            width="56px", height="22px",
            background=f"var(--{ACCENT}-9)",
            border_radius="11px",
            box_shadow="0 2px 6px rgba(0, 0, 0, 0.3)",
        )
    else:
        handle_content = rx.box(width="36px", height="4px", border_radius="2px",
                                background="var(--gray-6)")
    return rx.box(
        handle_content,
        id=handle_id,
        custom_attrs={
            "data-drawer-handle": drawer_id,
            "data-snap": "snap" if snap else "free",
        },
        tab_index=0 if snap else None,
        role="slider" if snap else None,
        aria_valuemin=1 if snap else None, aria_valuemax=3 if snap else None,
        aria_valuenow=2 if snap else None, aria_orientation="vertical" if snap else None,
        aria_label=AppState.tr["sheet_handle_aria"] if snap else None,
        display="flex", justify_content="center", align_items="center",
        width="100%", height="30px" if snap else "14px",
        cursor="ns-resize", flex_shrink="0", padding_top="4px" if snap else "0",
        _hover={} if snap else {"background": "var(--gray-3)"},
        _focus_visible={"background": "var(--gray-4)",
                        "box_shadow": "inset 0 0 0 2px var(--accent-8)"},
    )


def _start_hint() -> rx.Component:
    """A first-visit nudge over the empty map — gone the instant anything is
    selected (``AppState.has_imovel``, true for a real CAR record or the
    500 ha fallback square alike, see ``state/_imovel.py``). Deliberately
    ``pointer_events="none"``: it never needs a dismiss button or risks
    intercepting the very click it is asking for."""
    return rx.cond(
        # Also gone while the quick-start card is up: on a phone both sit
        # across the top of the map, and the card already says the same thing.
        ~AppState.has_imovel & ~(AppState.is_hydrated & AppState.show_quickstart),
        rx.box(
            rx.text(rx.cond(AppState.link_place, AppState.tr["link_place_hint"],
                            AppState.tr["start_hint"]),
                    size="2", weight="medium", color="white"),
            position="absolute", top="16px", left="50%",
            transform="translateX(-50%)",
            background=f"var(--{ACCENT}-9)", padding="8px 16px",
            border_radius="var(--radius-4)",
            box_shadow="0 2px 8px rgba(0,0,0,.25)",
            z_index="950",
            pointer_events="none",
            white_space="nowrap",
        ),
    )


def _mobile_group(value: str, icon: str, title, *children: rx.Component) -> rx.Component:
    """One collapsible cluster inside the mobile sheet's accordion — closed
    by default (see `_mobile_sheet()`'s own docstring for why)."""
    return rx.accordion.item(
        rx.accordion.header(
            rx.accordion.trigger(
                rx.hstack(
                    rx.icon(icon, size=13),
                    rx.text(title, size="1", weight="medium"),
                    spacing="2", align="center",
                ),
            ),
        ),
        rx.accordion.content(
            rx.vstack(*children, spacing="2", width="100%"),
            # Radix's own AccordionContent bakes in `padding_x:
            # var(--space-4)` (16px) — stacked on top of this box's own
            # `padding_x="4"`, that squeezed everything inward instead of
            # sitting flush with the rest of the sheet.
            padding_x="0",
        ),
        value=value,
    )


#: The two territory hues, read straight off the layer configs so the sidebar
#: swatch and the polygon on the map cannot drift apart.
TERRITORY_COLORS = {
    tipo: conf["color"] for tipo, conf in TERRITORIOS.items()
}


def _layer_swatch(color: str) -> rx.Component:
    """The colour a layer draws in, beside its switch — the same device
    naturametrics' biome legend uses, and the only thing that says which of
    these two overlays is the gold one without reading the label."""
    return rx.box(
        width="10px", height="10px", border_radius="2px",
        background=f"#{color}", flex_shrink="0",
    )


def _layers_panel() -> rx.Component:
    """The rows alone: the box over the map and the phone sheet each bring the title."""
    return rx.vstack(
        rx.select(
            list(ALL_BASEMAPS.keys()), custom_attrs={"aria-label": AppState.tr["layers_basemap"]},
            value=AppState.basemap,
            on_change=AppState.set_basemap,
            # size="2", not "1": at "1" (Radix's smallest control height)
            # stacked on top of this sidebar's own -3px font-size shrink,
            # the select's value text was rendering taller than the
            # trigger's own computed height and getting clipped at the top
            # — "2" has enough headroom built in to absorb the shrink
            # cleanly. Every other size="1" control in this panel is
            # unaffected; this is the one place plain text sits inside a
            # fixed-height control rather than flowing freely.
            size="2",
            width="100%",
        ),
        rx.cond(
            AppState.basemap_busy,
            rx.hstack(rx.spinner(size="1"),
                     rx.text(AppState.tr["layers_loading"], size="1"),
                     spacing="2", align="center"),
        ),
        rx.cond(
            AppState.basemap_error,
            rx.callout(AppState.basemap_error, icon="triangle-alert",
                      color_scheme="amber", size="1"),
        ),
        rx.cond(
            AppState.basemap.contains("spot"),
            rx.text(AppState.tr["layers_spot_hint"], size="1", color=MUTED),
        ),
        rx.hstack(
            labelled_switch(AppState.tr["layers_car_wms"], checked=AppState.show_car_layer, on_change=AppState.toggle_car_layer),
            _info_icon(AppState.tr["layers_car_wms_note"]),
            spacing="2", align="center",
        ),
        rx.hstack(
            labelled_switch(AppState.tr["layers_biomes"], checked=AppState.show_biomes, on_change=AppState.toggle_biomes),
            _info_icon(AppState.tr["layers_biomes_note"]),
            spacing="2", align="center",
        ),
        # Terras indígenas and unidades de conservação. Two switches sharing
        # one info note and one label toggle: they answer the same question
        # ("what protected areas are near this property"), and the swatch on
        # each row is what tells them apart on the map — gold and dark purple
        # — so the note does not have to.
        rx.hstack(
            _layer_swatch(TERRITORY_COLORS["indigena"]),
            labelled_switch(AppState.tr["layers_terras_indigenas"], checked=AppState.show_terras_indigenas, on_change=AppState.toggle_terras_indigenas),
            _info_icon(AppState.tr["layers_territorios_note"]),
            spacing="2", align="center",
        ),
        rx.hstack(
            _layer_swatch(TERRITORY_COLORS["conservacao"]),
            labelled_switch(AppState.tr["layers_unidades_conservacao"], checked=AppState.show_unidades_conservacao, on_change=AppState.toggle_unidades_conservacao),
            spacing="2", align="center",
        ),
        # Only offered while at least one of the two is drawn — a switch that
        # governs nothing currently on screen is noise.
        rx.cond(
            AppState.show_terras_indigenas | AppState.show_unidades_conservacao,
            rx.hstack(
                labelled_switch(AppState.tr["layers_territorios_labels"], checked=AppState.show_territorio_labels, on_change=AppState.toggle_territorio_labels),
                spacing="2", align="center", padding_left="calc(10px + var(--space-2))",
            ),
        ),
        spacing="3", width="100%", align_items="stretch",
    )


#: Desktop ("md" and up) only, now — the mobile drawer is `_mobile_sheet()`,
#: always mounted with its own drag-to-collapse rather than an open/close
#: toggle. Desktop keeps exactly the original collapsible in-flow panel:
#: an open 340px panel, or a slim always-visible rail when collapsed.
#: `id="desktop-sidebar"` on both branches below is read by the
#: `max-height`/`orientation: landscape` override in camposcope.py's head
#: style — width-only breakpoints (`display=[...]`) put a landscape phone
#: (often 700-930px wide, well past the "md" 768px cutoff) into this desktop
#: layout instead of `_mobile_sheet()`, on a viewport with nowhere near
#: desktop's usual height to spare.
def _sidebar() -> rx.Component:
    return rx.cond(
        AppState.sidebar_open,
        rx.vstack(
            rx.hstack(
                rx.spacer(),
                rx.el.button(
                    rx.icon("panel-left-close", size=18, aria_hidden="true"), type="button", class_name="cs-plain",
                    on_click=AppState.toggle_sidebar,
                    cursor="pointer",
                    aria_label=AppState.tr["sidebar_hide_aria"],
                    display="flex", align_items="center",
                    justify_content="center",
                    width="28px", height="28px",
                    border_radius="var(--radius-2)",
                    _hover={"background": "var(--gray-4)"},
                ),
                width="100%", padding_top="8px",
            ),
            search_panel(),
            checklist_card("side"),
            cadastral_card(),
            municipio_browser(),
            zones_panel(),
            width="340px", max_width="340px", min_width="340px",
            height="100%", overflow_y="auto",
            # +3px (~2pt) over the token default — see `components/
            # layout.py::section` for the same adjustment and rationale.
            padding_x="calc(var(--space-4) + 3px)",
            border_right=BORDER, background="var(--color-panel-solid)",
            align_items="stretch", spacing="0",
            display=["none", "none", "flex", "flex"],
            id="desktop-sidebar",
            # Every control in this panel uses text size="1"/"2"/"3" (Radix's
            # --font-size-N tokens) — redefining them here, once, at the
            # panel root, shrinks every one of them by 3px (~2.25pt) without
            # touching each individual rx.text call, and stays correct if
            # the app's theme scaling ever changes since it's relative to
            # the inherited value, not a hard-coded px number. Ported from
            # naturametrics' same fix to its layer_panel().
            style={
                "--font-size-1": "calc(var(--font-size-1) - 3px)",
                "--font-size-2": "calc(var(--font-size-2) - 3px)",
                "--font-size-3": "calc(var(--font-size-3) - 3px)",
            },
        ),
        # A coloured tab, not the small grey icon_button this used to be —
        # measured against the same complaint the mobile sheet's old plain
        # handle bar got: a tiny, gray, icon-only control in a thin rail
        # doesn't read as "click here," especially collapsed to its
        # smallest state. Same visual language as the mobile sheet's own
        # tab (_drag_handle()'s snap=True branch) for consistency.
        rx.box(
            rx.el.button(
                rx.icon("chevron-right", size=18, color="white", aria_hidden="true"), type="button",
                on_click=AppState.toggle_sidebar,
                cursor="pointer", border="0",
                aria_label=AppState.tr["sidebar_show_aria"],
                display="flex", align_items="center", justify_content="center",
                width="28px", height="56px",
                background=f"var(--{ACCENT}-9)",
                border_radius="0 8px 8px 0",
                box_shadow="2px 0 6px rgba(0, 0, 0, 0.2)",
                _hover={"background": f"var(--{ACCENT}-10)"},
            ),
            display=["none", "none", "flex", "flex"],
            align_items="center",
            padding="2",
            border_right=BORDER,
            background="var(--color-panel-solid)",
            height="100%",
            id="desktop-sidebar",
        ),
    )


def _mobile_sheet() -> rx.Component:
    """Below "md": the map's *only* interaction surface — one draggable
    bottom sheet replacing both the old full-screen sidebar overlay and the
    separate results drawer.

    **Always mounted, never "closed".** The old mobile sidebar was either a
    full-screen overlay or entirely absent (replaced by a floating
    reopen button) — two DOM states to keep in sync, and the moment it was
    "closed" every one of search/results/layers was unreachable except via
    that one small button. Here, "closed" is just the sheet's own peek snap
    point (80px: handle plus a sliver of the search bar) — always there,
    always draggable open, no separate affordance to find first.

    **Starts at "half"** (see `_SHEET_SCRIPT`'s `snapPoints()`), not peek —
    matching this app's own convention that the way in should be visible on
    load, not hidden a gesture away (the Canada page's `sidebar_open`
    default is the same call).
    """
    return rx.vstack(
        _drag_handle(drawer_id="mobile-sheet", handle_id="mobile-sheet-handle",
                    snap=True),
        rx.box(
            # A pending pick stays always visible, never behind a tap — it
            # needs an answer, not hiding. Everything else (the selected
            # property/square and its zones, the search form, the layer
            # toggles) now lives one level down: three independently
            # collapsible groups (closed by default — see `_mobile_group`)
            # inside ONE outer wrapper that can hide all three at once for
            # maximum map space, open by default so nothing about a first
            # visit changes. Mirrors naturametrics' own two-level sidebar
            # (`components/layer_panel.py::_group`/`_all_groups`).
            candidate_chooser(),
            checklist_card("sheet"),
            rx.accordion.root(
                rx.accordion.item(
                    rx.accordion.header(
                        rx.accordion.trigger(
                            rx.hstack(
                                rx.icon("panel-left", size=15),
                                rx.text(AppState.tr["mobile_panel_toggle"],
                                       size="2", weight="bold"),
                                spacing="2", align="center",
                            ),
                        ),
                    ),
                    rx.accordion.content(
                        rx.accordion.root(
                            _mobile_group(
                                "cadastro_zonas", "file-text",
                                AppState.tr["mobile_cadastro_zonas_toggle"],
                                cadastral_card(), zones_panel()),
                            _mobile_group(
                                "busca", "search",
                                AppState.tr["mobile_options_toggle"],
                                search_panel(), municipio_browser()),
                            _mobile_group(
                                "camadas", "layers",
                                AppState.tr["layers_title"],
                                _layers_panel()),
                            type="multiple",
                            variant="surface", width="100%",
                        ),
                        padding_x="0",
                    ),
                    value="panel",
                ),
                type="single", collapsible=True, variant="ghost",
                width="100%",
                default_value="panel",
            ),
            results_panel(),
            # +3px (~2pt) over the token default — see `components/
            # layout.py::section` for the same adjustment and rationale.
            padding_x="calc(var(--space-4) + 3px)",
            overflow_y="auto", flex="1", min_height="0",
            padding_bottom=BADGE_CLEARANCE,
            # Same font-size shrink as the desktop sidebar/results-drawer —
            # see the comment there.
            style={
                "--font-size-1": "calc(var(--font-size-1) - 3px)",
                "--font-size-2": "calc(var(--font-size-2) - 3px)",
                "--font-size-3": "calc(var(--font-size-3) - 3px)",
            },
        ),
        id="mobile-sheet",
        display=["flex", "flex", "none", "none"],
        flex_direction="column",
        # align="stretch", NOT rx.vstack's own default of "start" — the bug
        # this fixes: `align: start` compiles to `align-items: flex-start`,
        # which sizes this sheet's scrolling content box to its own
        # *content* width instead of the sheet's. The results panel's
        # min-content width is ~835px (the seven-tab list plus the data
        # tables), so on a portrait phone that box rendered 835px wide
        # inside a 390px sheet and `overflow: hidden` below simply cut the
        # excess off — no scrollbar, no way to reach it (measured live:
        # sheet 390px / scrollWidth 835px, the trajectory chart itself
        # drawn 797px wide). It only *looked* right in landscape because
        # 844px happens to be wider than that same 835px content.
        # `stretch` pins the box to the sheet's width, and its own
        # `overflow_y="auto"` (which the CSS Overflow spec promotes
        # overflow-x to `auto` alongside) then scrolls whatever is still
        # too wide, per element, the way the tab list already does.
        align="stretch",
        position="absolute", bottom="0", left="0", right="0",
        height="45vh", max_height="45vh",
        background="var(--color-panel-solid)",
        border_top_left_radius="var(--radius-4)",
        border_top_right_radius="var(--radius-4)",
        box_shadow="0 -4px 24px rgba(0, 0, 0, 0.25)",
        # Above the map's own panes (~700) and the legend (900) for the same
        # reason the old results-drawer sat at 1000 — this sheet now covers
        # that drawer's job too, so it takes over its z-index.
        z_index="1000",
        overflow="hidden",
        spacing="0",
    )


def _map() -> rx.Component:
    """The map, filling its box. Two overlays sit on top of it rather than
    sharing flex space with it: the desktop-only results drawer (unchanged
    position/behaviour from before this redesign) and the mobile-only
    unified sheet (`_mobile_sheet()`) — exactly one of the two is ever
    mounted at a given breakpoint. Kept as a single box with exactly the
    props Leaflet has always been given here — ``flex="1", height="100%",
    position="relative"`` — so the map's own layout is never at the mercy of
    a sibling's height.

    Neither overlay resizes the map's own container: both are
    ``position: absolute`` over it, so Leaflet's container never actually
    changes size when a drawer/sheet is dragged, only how much of it is
    visually covered — there is nothing here for `invalidateSize()` to fix
    (checked directly: dragging never changes `leaflet_map`'s own box
    dimensions). That gap is real on naturametrics, whose mobile map
    currently lives in a flex-sized box that *does* change size — out of
    scope for this pass.
    """
    return rx.box(
        leaflet_map(
            id="camposcope-map",
            center=AppState.center,
            zoom=AppState.zoom,
            custom_attrs={"role": "region", "aria-label": by_lang(MAP_LABEL, AppState.lang)},
            layers=AppState.map_layers,
            overlays=AppState.map_overlays,
            vectors=AppState.map_vectors,
            fit_bounds=AppState.fit_bounds,
            on_map_click=AppState.select_at_point,
            # Transições: two MapBiomas years at once, older left / newer
            # right, dragged apart with the divider this turns on
            # (leaflet_map.js's existing swipe machinery — ported, previously
            # unused in this app).
            swipe=AppState.map_swipe_enabled,
            width="100%",
            height="100%",
        ),
        map_legend(),
        scene_caption(AppState, AppState.lang),
        map_layers(_layers_panel(), top=rx.cond(AppState.has_imovel, "52px", "12px")),
        _start_hint(),
        candidate_chooser(on_map=True),
        share_button(AppState.has_imovel, AppState.imovel["kind"] == "imovel", AppState.lang, ACCENT,
                     clear=AppState.clear_property, clear_label=AppState.tr["clear_property"]),
        quickstart_card(AppState, accent=ACCENT, desktop_from=2),
        rx.box(
            _drag_handle(drawer_id="results-drawer",
                        handle_id="results-drag-handle", snap=False),
            results_panel(),
            id="results-drawer",
            display=["none", "none", "flex", "flex"],
            position="absolute",
            bottom="0",
            left="0",
            right="0",
            max_height="42vh",
            # Dragged taller than its content, the map used to show below it.
            background=rx.cond(AppState.has_imovel, "var(--color-panel-solid)", "transparent"),
            overflow_y="auto",
            padding_bottom=rx.cond(AppState.has_imovel, BADGE_CLEARANCE, "0"),
            flex_direction="column",
            # Leaflet's own panes (tile/overlay/marker/popup) use z-index up to
            # ~700 internally; anything lower than that sits UNDER the map and
            # is invisible except for whatever sliver Leaflet doesn't paint —
            # exactly the bug this value fixes. The legend sits at 900, so the
            # drawer stays above it too.
            z_index="1000",
            # Same font-size shrink as the desktop sidebar — see the comment
            # there. Deliberately scoped to this box, not map_legend() above
            # (an on-map overlay, not "the sidebar"), same distinction
            # naturametrics' own layer_panel()-only fix drew.
            style={
                "--font-size-1": "calc(var(--font-size-1) - 3px)",
                "--font-size-2": "calc(var(--font-size-2) - 3px)",
                "--font-size-3": "calc(var(--font-size-3) - 3px)",
            },
        ),
        _mobile_sheet(),
        flex="1",
        height="100%",
        position="relative",
        # NOT rx.script(_SHEET_SCRIPT) as a child — that compiles to a plain
        # <script> body nested inside react-helmet's <Helmet>, and neither
        # React's own commit (scripts inserted as JSX children are set via
        # innerHTML, which browsers refuse to execute) nor Helmet's here ever
        # actually ran it: confirmed live via headless Chromium + CDP,
        # window._csResizeInit stayed false and a simulated drag never moved
        # the drawer. on_mount=rx.call_script(...) fires through Reflex's own
        # event pipeline instead — the same mechanism already proven to work
        # for the per-chart PNG export buttons (components/export_widgets.py)
        # — so the browser actually executes it once this box mounts.
        on_mount=rx.call_script(_SHEET_SCRIPT),
    )


def index() -> rx.Component:
    return rx.vstack(
        skip_link(AppState.lang),
        page_language(AppState.lang),
        place_script(),
        rx.box(
            rx.cond(AppState.searching, AppState.tr["search_button_busy"],
                    rx.cond(AppState.imovel["municipio"],
                            f"{AppState.tr['cadastro_title']}: {AppState.imovel['municipio']} / {AppState.imovel['uf']}", "")),
            role="status", class_name="cs-sr-only",
        ),
        header(),
        rx.hstack(
            _sidebar(),
            _map(),
            role="main", id=MAIN_ID, tab_index=-1,
            width="100%",
            flex="1",
            spacing="0",
            overflow="hidden",
        ),
        width="100vw",
        height="100vh",
        spacing="0",
        overflow="hidden",
    )
