"""The "Recuperar" page: squares of 1 ha, the usual reserve percentage and a suggested order.

Sentences are built here from ``services/recover.py``'s numbers, in both languages. They compare
hectares with a percentage and never say what a property owes or may sell (decision D9).
"""

from __future__ import annotations

import asyncio
import logging
import math
from typing import Any, Dict, List

import reflex as rx
from shapely.geometry import shape

from ..report_kit.text import fmt_num
from ..services import recover, recover_species
from ..services.uf_lookup import uf_for_point
from ..translations import get_translations
from ._proxy import plain

logger = logging.getLogger(__name__)


class RecoverMixin(rx.State, mixin=True):
    recover_busy: bool = False
    #: "" | "large" | "failed"
    recover_problem: str = ""
    #: ``recover.build``'s result without the picture.
    recover_data: Dict[str, Any] = {}
    recover_picture: Dict[str, Any] = {}
    #: The percentage being compared; starts at the usual one of the place.
    recover_pct: float = 0.0
    recover_species: Dict[str, Any] = {}
    recover_species_busy: bool = False
    recover_species_problem: bool = False

    @rx.event(background=True)
    async def run_recover(self):
        """Once for each area, and only on this page.

        Started on the server (the page's ``on_load`` and the events that open a property): a component's
        ``on_mount`` does not fire again when only its ``key`` changes.
        """
        async with self:
            if self.router.url.path.rstrip("/") != "/recuperar":
                return
            geojson, point = plain(self.imovel_geojson), list(self.address_point)
            if not geojson or self.recover_busy or self.recover_data:
                return
            uf = self.imovel.get("uf") or (uf_for_point(*point) if len(point) == 2 else "") or ""
            self.recover_busy, self.recover_problem = True, ""
        problem, data = "", {}
        try:
            data = await asyncio.to_thread(recover.build, geojson, uf)
        except recover.TooLarge:
            problem = "large"
        except Exception:                              # noqa: BLE001
            logger.exception("The recovery squares failed")
            problem = "failed"
        async with self:
            if plain(self.imovel_geojson) != geojson:  # another area was chosen meanwhile
                self.recover_busy = False
                return self.__class__.run_recover
            self.recover_busy, self.recover_problem = False, problem
            self.recover_picture = data.pop("picture", {})
            self.recover_data = data
            self.recover_pct = data["reserve"]["pct"] if data else 0.0
        return self.__class__.run_recover_species if data else None

    @rx.event(background=True)
    async def run_recover_species(self):
        """After the squares, on its own: it depends on another service and takes longer."""
        async with self:
            geojson, data = plain(self.imovel_geojson), plain(self.recover_data)
            if not geojson or not data or self.recover_species or self.recover_species_busy:
                return
            self.recover_species_busy, self.recover_species_problem = True, False
        found: Dict[str, Any] = {}
        try:
            middle = shape(geojson).centroid
            found = await asyncio.to_thread(recover_species.build, geojson, data["uf"], data["biome"],
                                            recover.sirgas_utm(middle.x, middle.y))
        except Exception:                              # noqa: BLE001
            logger.exception("The species near the property failed")
        async with self:
            self.recover_species_busy = False
            if plain(self.imovel_geojson) != geojson:
                return self.__class__.run_recover_species
            self.recover_species, self.recover_species_problem = found, not found

    @rx.event
    def retry_recover(self):
        self.recover_problem = ""
        return self.__class__.run_recover

    @rx.event
    def set_recover_pct(self, pct: float) -> None:
        self.recover_pct = float(pct)

    # The map's own framing stops at zoom 12, too far to tell the squares apart, so a property gives
    # its centre and zoom here. Without one, the map follows the search as on the main page.
    @rx.var
    def recover_center(self) -> List[float]:
        if not self.imovel_geojson:
            return self.center
        west, south, east, north = shape(plain(self.imovel_geojson)).bounds
        return [(south + north) / 2, (west + east) / 2]

    @rx.var
    def recover_zoom(self) -> int:
        if not self.imovel_geojson:
            return self.zoom
        west, south, east, north = shape(plain(self.imovel_geojson)).bounds
        span = max(east - west, (north - south) / math.cos(math.radians((north + south) / 2)), 1e-4)
        return max(5, min(17, int(math.log2(450 * 360 / (256 * span)))))

    @rx.var
    def recover_fit(self) -> List[List[float]]:
        return [] if self.imovel_geojson else self.fit_bounds

    @rx.var
    def recover_href(self) -> str:
        return self._recover_link("/recuperar")

    @rx.var
    def analysis_href(self) -> str:
        return self._recover_link("/")

    def _recover_link(self, path: str) -> str:
        parts = [f"lang={self.lang}"]
        if self.imovel.get("cod_imovel"):
            parts.insert(0, f"car={self.imovel['cod_imovel']}")
        elif len(self.address_point) == 2 and self.imovel:
            parts.insert(0, f"lat={self.address_point[0]}&lon={self.address_point[1]}")
        return f"{path}?{'&'.join(parts)}"

    @rx.var(cache=False)
    def recover_layers(self) -> List[Dict[str, Any]]:
        """The background and the CAR outlines, without the analysis layer of the main page."""
        return [x for x in self.map_layers if str(x["id"]).startswith(("basemap:", "car:"))]

    @rx.var(cache=False)
    def recover_overlays(self) -> Dict[str, Any]:
        shapes = [f for f in self.map_overlays.get("features", []) if f["properties"].get("role") != "ring"]
        if self.recover_picture:
            shapes.insert(0, {"type": "Feature", "geometry": None,
                              "properties": {"role": "picture", **self.recover_picture}})
        return {"type": "FeatureCollection", "features": shapes}

    @rx.var
    def recover_species_view(self) -> Dict[str, Any]:
        d = plain(self.recover_species)
        if not d:
            return {}
        t, lang = get_translations(self.lang), self.lang

        def rows(items: List[Dict[str, Any]]) -> List[Dict[str, str]]:
            return [{"name": x["name"], "common": x["common"], "records": fmt_num(x["records"], 0, lang)}
                    for x in items]

        biome = self.recover_data.get("biome", "")
        return {
            "where": t["rec_sp_where"].format(k=d["km"], u=self.recover_data.get("uf", ""), b=biome),
            "tree": rows(d["tree"]), "small": rows(d["small"]), "animals": rows(d["animals"]),
            "none": not d["tree"] and not d["small"], "open": t["rec_sp_open"].format(b=biome) if d["open"] else "",
        }

    @rx.var(cache=False)
    def recover_view(self) -> Dict[str, Any]:
        """Every sentence and number of the panel, ready to show."""
        d = plain(self.recover_data)
        if not d:
            return {}
        t, lang = get_translations(self.lang), self.lang

        def n(value: float, places: int = 1) -> str:
            return fmt_num(value, places, lang)

        def pct(value: float) -> str:
            return n(value, 0 if float(value).is_integer() else 1)

        total, reserve = d["total_ha"], d["reserve"]
        here = recover.against(total, d["native_ha"], self.recover_pct)
        share = 100 * d["native_ha"] / total if total else 0
        why = t["rec_why_out"] if not reserve["amazon"] else t["rec_why_amazon"].format(
            v=", ".join(f"{t['rec_veg_' + k]} ({n(ha, 0)} ha)" for k, ha in
                        sorted(d["vegetation"].items(), key=lambda x: -x[1]) if ha >= 0.01 * total) or "—")
        if reserve["amazon"] and not reserve["sure"]:
            why += " " + t["rec_why_mixed"].format(b=d["biome"])
        names = {k: t["rec_kind_" + k] for k in recover.KINDS}
        steps = [{"years": t["rec_years"].format(a=s["from"], b=s["to"]), "ha": n(s["ha"]) + " ha",
                  "what": "; ".join(f"{names[p['kind']]}: {n(p['ha'])} ha" for p in s["parts"])}
                 for s in recover.plan(d["rows"], here["gap_ha"])]
        gap = abs(here["gap_ha"])
        return {
            "native": t["rec_native"].format(ha=n(d["native_ha"]), p=n(share, 0), y=recover.YEAR),
            "native_2008": t["rec_native_2008"].format(ha=n(d["native_2008_ha"]), y=recover.YEAR_LAW),
            "usual": t["rec_usual"].format(p=pct(reserve["pct"])), "why": why,
            "chosen_usual": self.recover_pct == reserve["pct"],
            "compare": t["rec_above" if here["above"] else "rec_below"].format(
                g=n(gap), p=pct(self.recover_pct), t=n(here["target_ha"])),
            "above": here["above"], "gap": n(gap), "native_width": f"{min(share, 100):.1f}%",
            "mark_left": f"{min(self.recover_pct, 100):.1f}%", "mark": pct(self.recover_pct) + " %",
            "options": [{"pct": p, "label": pct(p) + " %", "on": self.recover_pct == p}
                        for p in [reserve["pct"], *reserve["unusual"]]],
            "has_options": bool(reserve["unusual"]),
            "strip": t["rec_strip"].format(s=n(d["strip_ha"]), o=n(d["strip_open_ha"]), k=n(d["river_km"]))
            if d["rivers_loaded"] and d["river_km"] else t["rec_strip_none" if d["rivers_loaded"] else "rec_strip_failed"],
            "protect_note": t["rec_protect_note"].format(
                s=t["rec_rivers_scale"].format(s=d["rivers_scale"]) if d["rivers_loaded"] else ""),
            "steep": t["rec_steep"].format(a=n(d["steep_ha"]), b=n(d["sloping_ha"])),
            "kinds": [{"name": names[r["kind"]], "color": r["color"], "squares": n(r["squares"], 0),
                       "ha": n(r["ha"])} for r in d["rows"] if r["squares"]],
            "steps": steps, "steps_note": t["rec_steps_above" if here["above"] else "rec_steps_below"],
            "small": total < 20,
            "modules": bool(0 < float(self.imovel.get("m_fiscal") or 0) <= 4),
        }


__all__ = ["RecoverMixin"]
