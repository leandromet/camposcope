"""One clear day of satellite imagery, or two with the curtain between them; both pages.

Asked for by a click, never on its own. While a scene shows, it stands in the place of the results
tab's own layer (``map_layers``); any request for that layer takes the scene away again, so the map
always shows the last thing asked for.
"""

from __future__ import annotations

import asyncio
import logging
from typing import Any, Dict, List

import reflex as rx

from ..services import clear_scene
from ._proxy import plain

logger = logging.getLogger(__name__)

VIEWS = ("new", "both")


class SceneMixin(rx.State, mixin=True):
    """The scenes found for the selected area, and which of them the map shows."""

    #: "" (none), "new" (the clearest recent day) or "both" (before and after).
    scene_view: str = ""
    scene_running: bool = False
    #: A key of the translation table: why there is nothing, or less than was asked.
    scene_note: str = ""
    #: "old" / "new" -> date, satellite and the like (services/clear_scene.py::Scene.to_dict).
    scene_old: Dict[str, Any] = {}
    scene_new: Dict[str, Any] = {}
    scene_specs: Dict[str, Dict[str, Any]] = {}
    _scene_area: str = ""

    @rx.event
    def hide_scene(self) -> None:
        self.scene_view = ""

    def _scene_layers(self) -> List[Dict[str, Any]]:
        """The layers for the map, below the outlines (z 5 and up) and above the base map."""
        if self.scene_view == "both":
            return [{**self.scene_specs[k], "id": f"swipe:{self.scene_specs[k]['id']}", "clip": side,
                     "z_index": z}
                    for k, side, z in (("old", "left", 3), ("new", "right", 4)) if k in self.scene_specs]
        return [self.scene_specs["new"]] if "new" in self.scene_specs else []

    @rx.event(background=True)
    async def show_scene(self, view: str):
        """Find the scenes the first time, then only switch between them."""
        if view not in VIEWS:
            return
        async with self:
            area = clear_scene.area_of(plain(self.zones_geojson))
            key = clear_scene.area_key(area)
            if not area or self.scene_running:
                return
            known = key == self._scene_area
            if known:
                self._settle_scene(view)
                return self._show_the_map()
            self.scene_running = True
            self.scene_note = ""
        loop = asyncio.get_running_loop()
        found: Dict[str, Any] = {}
        specs: Dict[str, Any] = {}
        try:
            found = await loop.run_in_executor(None, clear_scene.find, area)
            wanted = [k for k in ("old", "new") if found[k]]
            made = await asyncio.gather(*[
                loop.run_in_executor(None, clear_scene.scene_spec, found[k], area) for k in wanted])
            specs = {k: s for k, s in zip(wanted, made) if s}
            failed = len(specs) < len(wanted)
        except Exception as exc:                       # noqa: BLE001
            logger.warning("Clear scene search failed: %s", exc)
            failed = True
        async with self:
            if clear_scene.area_key(clear_scene.area_of(plain(self.zones_geojson))) != key:
                return                     # another property meanwhile; choosing it reset all this
            self.scene_running = False
            if failed:
                self.scene_note = "scene_failed"
                return
            self._scene_area = key
            self.scene_specs = specs
            self.scene_new = found["new"] or {}
            # A "before" of another season would compare the season, not the years.
            self.scene_old = (found["old"] or {}) if found["same_season"] else {}
            self._settle_scene(view)
        return self._show_the_map()

    def _show_the_map(self):
        """On a phone the open legend would hide the image and its dates."""
        if self.scene_view and not self.scene_note:
            return rx.call_script("window.innerWidth < 768", callback=self.__class__.close_legend)

    @rx.event
    def close_legend(self, narrow: bool) -> None:
        if narrow:
            self.legend_open = False

    def _settle_scene(self, view: str) -> None:
        self.scene_note = ""
        if not self.scene_new:
            self.scene_view, self.scene_note = "", "scene_none"
        elif view == "both" and not self.scene_old:
            self.scene_view, self.scene_note = "new", "scene_no_pair"
        else:
            self.scene_view = view
