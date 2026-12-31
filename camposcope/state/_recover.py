"""The "Recuperar" page: the squares, the usual reserve percentage and a suggested order.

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

from ..config import mapbiomas as mb
from ..config.datasets import BASEMAPS, HANSEN_GFC, is_ee_basemap
from ..config.settings import DEFAULT_BASEMAP
from ..report_kit.text import fmt_date, fmt_num
from ..services import layers as layer_service
from ..services import recover, recover_images, recover_report, recover_species, report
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
    #: The image behind the squares ("" = only the background) and those already made for this property.
    recover_image: str = ""
    recover_images: Dict[str, Dict[str, Any]] = {}
    recover_image_failed: bool = False
    recover_squares: bool = True
    recover_springs: bool = True
    recover_file_busy: bool = False
    recover_file_problem: bool = False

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
            modules = float(self.imovel.get("m_fiscal") or 0)
            municipality = str(self.imovel.get("cod_municipio_ibge") or "")
            self.recover_busy, self.recover_problem = True, ""
        problem, data = "", {}
        try:
            data = await asyncio.to_thread(recover.build, geojson, uf, modules, municipality)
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
    def toggle_recover_squares(self, on: bool) -> None:
        self.recover_squares = on

    @rx.event
    def toggle_recover_springs(self, on: bool) -> None:
        self.recover_springs = on

    @rx.event(background=True)
    async def set_recover_image(self, key: str):
        """Show an image; the first time for this property, make it."""
        key = key if key in recover_images.IMAGES else ""
        async with self:
            self.recover_image, self.recover_image_failed = key, False
            geojson = plain(self.imovel_geojson)
            if not key or not geojson or key in self.recover_images:
                return
        made = None
        try:
            made = await asyncio.to_thread(recover_images.build, key, geojson)
        except Exception:                              # noqa: BLE001
            logger.exception("The image %s failed", key)
        async with self:
            if plain(self.imovel_geojson) != geojson:  # another property meanwhile
                return
            if made:
                self.recover_images = {**plain(self.recover_images), key: made}
            elif self.recover_image == key:
                self.recover_image_failed = True

    @rx.event(background=True)
    async def download_recover(self, fmt: str):
        """The page as a file, once the species have answered or given up."""
        fmt = "html" if fmt == "html" else "pdf"
        async with self:
            if self.recover_file_busy or not self.recover_data:
                return
            self.recover_file_busy, self.recover_file_problem = True, False
        for _ in range(100):
            async with self:
                waiting = self.recover_species_busy
            if not waiting:
                break
            await asyncio.sleep(0.3)
        async with self:
            lang, t = self.lang, get_translations(self.lang)
            geojson, picture = plain(self.imovel_geojson), plain(self.recover_picture)
            points = plain(self.recover_data).get("spring_points") or []
            view, species = plain(self.recover_view), plain(self.recover_species_view)
            prop = {k: plain(getattr(self, k)) for k in (
                "imovel", "zones", "zones_geojson", "area_calculada_ha", "area_local_ha", "area_utm_zone",
                "area_delta_ha", "area_delta_pct")}

        def make() -> bytes:
            figure = recover_report.recover_map(geojson, picture, points, view["kinds"], t, view["square"])
            return report.render(recover_report.build(
                view=view, species=species, figure=figure, t=t, lang=lang, **prop), fmt)

        try:
            data = await asyncio.to_thread(make)
        except Exception:                              # noqa: BLE001
            logger.exception("The recovery report failed")
            async with self:
                self.recover_file_busy, self.recover_file_problem = False, True
            return
        async with self:
            self.recover_file_busy = False
        return rx.download(data=data, filename=recover_report.filename(prop["imovel"], fmt),
                           mime_type="application/pdf" if fmt == "pdf" else "text/html")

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
        found = [x for x in self.map_layers if str(x["id"]).startswith(("basemap:", "car:"))]
        if is_ee_basemap(self.basemap):            # chosen on the main page; here it is one of the images
            found = [layer_service.basemap_spec(DEFAULT_BASEMAP), *(x for x in found if x["id"].startswith("car:"))]
        image = plain(self.recover_images).get(self.recover_image, {}).get("spec")
        return [*found, image] if image else found

    @rx.var
    def recover_basemap(self) -> str:
        return self.basemap if self.basemap in BASEMAPS else DEFAULT_BASEMAP

    @rx.var
    def recover_image_view(self) -> Dict[str, Any]:
        """What goes under the list of images: its date, its colours, or why there is none."""
        t, lang, key = get_translations(self.lang), self.lang, self.recover_image
        d = plain(self.recover_images).get(key)
        if not key or d is None:
            return {"text": "", "colors": [], "busy": bool(key) and not self.recover_image_failed}
        text, colors = "", []
        if d["empty"]:
            text = t["rec_img_empty_spot" if key.startswith("spot") else "rec_img_empty"]
        elif key.startswith("spot"):
            one = d["first"] == d["last"]
            text = t["rec_img_spot_day" if one else "rec_img_spot_text"].format(
                a=fmt_date(d["first"], lang), b=fmt_date(d["last"], lang), p=fmt_num(d["covered"], 0, lang))
            if d["last"] > recover_images.CUTOFF:
                text += " " + t["rec_img_spot_after"]
        elif "satellite" in d:
            text = f"{d['satellite']}, {fmt_date(d['first'], lang)}"
        elif "classes" in d:
            text = t["rec_img_cover"]
            names = mb.MAPBIOMAS_LABELS[lang]
            colors = [{"color": mb.MAPBIOMAS_COLOR_MAP[c], "name": names.get(c, str(c))} for c in d["classes"][:12]]
        else:
            text = t["rec_img_loss_note"]
            colors = [{"color": HANSEN_GFC["loss_color"], "name": t["rec_img_loss_red"]},
                      {"color": HANSEN_GFC["gain_color"], "name": t["rec_img_loss_green"]}]
        return {"text": text, "colors": colors, "busy": False}

    @rx.var(cache=False)
    def recover_overlays(self) -> Dict[str, Any]:
        shapes = [f for f in self.map_overlays.get("features", []) if f["properties"].get("role") != "ring"]
        points = plain(self.recover_data).get("spring_points") or []
        if points and self.recover_springs:
            shapes.append({"type": "Feature", "properties": {"role": "spring"},
                           "geometry": {"type": "MultiPoint", "coordinates": points}})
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
        square = f"{d['square_ha']:g}".replace(".", "," if lang == "pt" else ".")
        ref = recover.reference(total, d["native_ha"], d["native_2008_ha"], self.recover_pct, d["modules"])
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
                 for s in recover.plan(d["rows"], ref["missing_2008"], ref["missing_after"],
                                       d["strip_lost_ha"] + d["strip_old_ha"])]
        gap = abs(here["gap_ha"])
        compare = t["rec_above" if here["above"] else "rec_below"].format(
            g=n(gap), p=pct(self.recover_pct), t=n(here["target_ha"]))
        share_2008 = 100 * d["native_2008_ha"] / total if total else 0
        back = max(0.0, d["native_ha"] - d["native_2008_ha"] + d["lost_ha"])
        result = " ".join(x for x in (
            t["rec_missing"].format(g=n(ref["missing_ha"])),
            t["rec_missing_2008"].format(g=n(ref["missing_2008"])) if ref["missing_2008"] else "",
            t["rec_missing_after"].format(g=n(ref["missing_after"])) if ref["missing_after"] else "") if x
        ) if ref["missing_ha"] else t["rec_missing_none"] if ref["small"] else compare
        mark = 100 * ref["target_ha"] / total if total else 0
        return {
            "native": t["rec_native"].format(ha=n(d["native_ha"]), p=n(share, 0), y=recover.YEAR),
            "native_2008": t["rec_native_2008"].format(ha=n(d["native_2008_ha"]), p=n(share_2008, 0), y=recover.YEAR_LAW),
            "usual": t["rec_usual"].format(p=pct(reserve["pct"])), "why": why,
            "chosen_usual": self.recover_pct == reserve["pct"],
            "compare": compare, "result": result,
            "change": t["rec_change"].format(a=n(d["lost_ha"]), b=n(back)),
            "reference": (t["rec_ref_small"] if ref["small"] else t["rec_ref_small_no"]).format(
                m=n(d["modules"], 1), t=n(ref["target_ha"])) if 0 < d["modules"] <= recover.SMALL_MODULES else "",
            "dates": [{"what": t["rec_row_" + key], "then": n(then), "now": n(now)} for key, then, now in (
                ("native", d["native_2008_ha"], d["native_ha"]), ("ref", ref["target_ha"], ref["target_ha"]),
                ("missing", ref["then_missing"], ref["missing_ha"]))],
            "law_2008": t["rec_law_2008"] if ref["missing_2008"] else "",
            "law_after": t["rec_law_after"] if ref["missing_after"] else "",
            "above": here["above"], "gap": n(gap), "native_width": f"{min(share, 100):.1f}%",
            "mark_left": f"{min(mark, 100):.1f}%", "mark": "2008" if ref["small"] else pct(self.recover_pct) + " %",
            "options": [{"pct": p, "label": pct(p) + " %", "on": self.recover_pct == p}
                        for p in [reserve["pct"], *reserve["unusual"]]],
            "chosen": pct(self.recover_pct) + " %", "has_options": bool(reserve["unusual"]),
            "rivers": (t["rec_rivers"].format(k=n(d["river_km"])) if d["river_km"] else t["rec_rivers_none"])
            if d["rivers_loaded"] else t["rec_rivers_failed"],
            "springs": t["rec_springs_failed"] if not d["springs_loaded"] else
            t["rec_springs_unknown"] if not d["springs"] and not d["springs_known"] else
            t["rec_springs_none"] if not d["springs"] else
            t["rec_springs_one"] if d["springs"] == 1 else t["rec_springs"].format(n=n(d["springs"], 0)),
            "strip": t["rec_strip"].format(s=n(d["strip_ha"]), o=n(d["strip_open_ha"])) if d["strip_ha"] else "",
            "strip_2008": t["rec_strip_2008"].format(
                w=t["rec_strip_state"] if d["modules"] > recover.SMALL_MODULES else f"{d['old_river_m']} m",
                q=d["old_spring_m"], x=n(d["strip_lost_ha"] + d["strip_old_ha"]), a=n(d["strip_lost_ha"]),
                b=n(d["strip_old_ha"])) if d["strip_open_ha"] and d["modules"] else "",
            "protect_note": t["rec_protect_note"].format(
                s=t["rec_rivers_scale"].format(s=d["rivers_scale"]) if d["rivers_loaded"] else ""),
            "steep": t["rec_steep"].format(a=n(d["steep_ha"]), b=n(d["sloping_ha"])),
            "kinds": [{"name": names[r["kind"]], "color": r["color"], "squares": n(r["squares"], 0),
                       "ha": n(r["ha"])} for r in d["rows"] if r["squares"]],
            "square": square, "order_note": " ".join([t["rec_order_note"].format(s=square),
                                                      *([t["rec_order_big"]] if d["square_ha"] > 1 else [])]),
            "steps": steps, "steps_note": t["rec_steps_below" if ref["missing_ha"] else "rec_steps_above"],
            "small": total < 20,
        }


__all__ = ["RecoverMixin"]
