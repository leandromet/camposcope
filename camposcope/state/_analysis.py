"""The MapBiomas trajectory analysis (doc/06-ee-layers.md, Phase 3).

Runs as a Reflex **background event handler** so the cadastral card, boundary
and rings are already on screen and interactive while this is still running
(doc/02-architecture.md §4) — the SICAR half completes in ~1 s and paints the
map; this half can take longer and must never block it.

The DataFrame is serialised to a list of dicts for state, because a state var
must be JSON-able (constraint C2 extends the same discipline to pandas: nothing
that cannot cross the WebSocket lives here).
"""

from __future__ import annotations

import asyncio
import logging
from typing import Any, Dict, List

import plotly.graph_objects as go
import reflex as rx

from ..components import charts
from ..components.then_and_now import then_and_now_figure, then_and_now_height
from ..config import ibge_vegetation as ibge_cfg
from ..config import mapbiomas as mb
from ..config.cover_groups import MAPBIOMAS_SCHEME
from ..services import cover_summary
from ..translations import get_translations
from ._proxy import plain

logger = logging.getLogger(__name__)


class AnalysisMixin(rx.State, mixin=True):
    """MapBiomas history: the job, its result, its failure."""

    history_running: bool = False
    history_error: str = ""
    #: Long-format rows: zone_key, zone_label, year, class_id, pixels, area_ha,
    #: class_pt, class_en, color. One fetch serves every zone and every year.
    history_rows: List[Dict[str, Any]] = []
    history_year_start: int = mb.MAPBIOMAS_YEAR_START
    history_year_end: int = mb.MAPBIOMAS_YEAR_END
    history_degraded: bool = False
    history_notes: List[str] = []
    #: Full Provenance.to_dict() — services/exports.py and services/report.py
    #: read this for constraint C6 (every number traceable to the dataset/
    #: reducer/scale that produced it); history_degraded/history_notes above
    #: predate this and stay for the on-screen callout, which does not need
    #: the whole record.
    history_provenance: Dict[str, Any] = {}

    #: Which zone the chart and results tabs describe. Defaults to the property.
    active_zone: str = "imovel"
    #: Hectares vs. percentage share — the toggle the chart reads.
    history_normalise: bool = False
    #: Which year's class breakdown the Cobertura table shows, and — via
    #: LayersMixin.mapbiomas_map_layers — which year's MapBiomas tile draws on
    #: the map while this tab is active. One selector drives both, so the
    #: table and the map never show two different years at once.
    mapbiomas_layer_year: int = mb.MAPBIOMAS_YEAR_END

    @rx.var(cache=True, deps=["history_rows", "zones", "active_zone", "imovel", "lang"], auto_deps=False)
    def then_now_rows(self) -> List[Dict[str, Any]]:
        """The groups at both ends of the series, for the chart and its table."""
        return self._cover_result()["then_now"]

    @rx.var(cache=True, deps=["history_rows", "zones", "active_zone", "imovel", "lang"], auto_deps=False)
    def then_now_figure(self) -> go.Figure:
        return then_and_now_figure(self._cover_result()["then_now"], getattr(self, "lang", "pt"))

    @rx.var(cache=True, deps=["history_rows", "zones", "active_zone", "imovel", "lang"], auto_deps=False)
    def then_now_height(self) -> str:
        return f"{then_and_now_height(self._cover_result()['then_now'])}px"

    #: The chart and the table in about eight groups instead of the official classes
    #: (config/cover_groups.py). The map and its legend keep the official classes either way.
    cover_simple: bool = False

    @rx.event
    def set_cover_detail(self, value: str | list[str]) -> None:
        # rx.segmented_control passes str | list[str]
        self.cover_simple = (value[0] if isinstance(value, list) else value) == "simple"

    def _cover_rows(self) -> List[Dict[str, Any]]:
        """The active zone's rows, in the detail chosen."""
        rows = self.history_rows_for_zone
        return MAPBIOMAS_SCHEME.rows(rows) if self.cover_simple else rows

    def _breakdown(self, rows: List[Dict[str, Any]], year: int, lang: str) -> List[Dict[str, Any]]:
        """One year's classes, largest first."""
        rows = [r for r in rows if r["year"] == year]
        total = sum(r["area_ha"] for r in rows) or 1.0
        out = [
            {"class_label": r["class_en" if lang == "en" else "class_pt"], "color": r["color"],
             "area_ha": round(r["area_ha"], 2),
             "area_pct": round(100.0 * r["area_ha"] / total, 1)}
            for r in rows
        ]
        out.sort(key=lambda r: r["area_ha"], reverse=True)
        return out

    @rx.var
    def has_history(self) -> bool:
        return bool(self.history_rows)

    def _cover_result(self) -> Dict[str, Any]:
        """What the top of the tab says, from rows already here (services/cover_summary.py)."""
        return cover_summary.result(
            plain(self.history_rows), plain(self.zones), self.active_zone,
            getattr(self, "imovel", {}).get("kind", ""), MAPBIOMAS_SCHEME, getattr(self, "lang", "pt"))

    @rx.var(cache=True, deps=["history_rows", "zones", "active_zone", "imovel", "lang"], auto_deps=False)
    def cover_sentence(self) -> str:
        return self._cover_result()["sentence"]

    @rx.var(cache=True, deps=["history_rows", "zones", "imovel", "lang"], auto_deps=False)
    def cover_difference(self) -> Dict[str, str]:
        """The property against all the rings together, whichever zone the tab shows."""
        return self._cover_result()["difference"]

    @rx.var
    def history_rows_for_zone(self) -> List[Dict[str, Any]]:
        zone = self.active_zone
        return [r for r in self.history_rows if r["zone_key"] == zone]

    @rx.var(
        cache=True,
        deps=["history_rows", "active_zone", "mapbiomas_layer_year", "lang", "cover_simple"],
        auto_deps=False,
    )
    def history_table_rows(self) -> List[Dict[str, Any]]:
        """The active zone's class breakdown for ``mapbiomas_layer_year``,
        largest first — the compact table shown beside the trajectory chart
        (not one row per year: forty years of every class would not fit).
        Explicit ``deps``: ``lang`` is read via ``getattr`` (see
        ``ImovelMixin.disclosure``), invisible to auto-detection — without
        this the table's class names would stick to whichever language was
        active when the property was first loaded."""
        return self._breakdown(self._cover_rows(), self.mapbiomas_layer_year, getattr(self, "lang", "pt"))

    @rx.var(cache=True, deps=["history_rows", "active_zone", "mapbiomas_layer_year", "lang"], auto_deps=False)
    def map_legend_rows(self) -> List[Dict[str, Any]]:
        """What the map shows: always the official classes and colours."""
        return self._breakdown(self.history_rows_for_zone, self.mapbiomas_layer_year,
                               getattr(self, "lang", "pt"))

    @rx.event
    def set_mapbiomas_layer_year(self, year: str) -> None:
        # rx.select always passes a string (see UIMixin.set_lang for the same
        # rule applied to rx.segmented_control).
        self.mapbiomas_layer_year = int(year)
        return self.__class__.mint_analysis_layer

    @rx.var(
        cache=True,
        deps=["history_rows", "active_zone", "history_normalise", "imovel", "lang", "cover_simple"],
        auto_deps=False,
    )
    def history_figure(self) -> go.Figure:
        """Built server-side from already-fetched rows — never a fresh EE call.

        Cached so switching UI tabs or toggling something unrelated does not
        rebuild the figure; explicit ``deps`` because ``lang`` and ``imovel``
        are read via ``getattr`` for cross-mixin access (see
        ``ImovelMixin.disclosure``), which Reflex's auto-dependency scan
        cannot see — only ``history_normalise`` would be auto-detected.
        """
        return charts.land_cover_history_figure(
            self._cover_rows(),
            grouped=self.cover_simple,
            lang=getattr(self, "lang", "pt"),
            normalise=self.history_normalise,
            registration_year=getattr(self, "imovel", {}).get("ano_criacao") or None,
        )

    @rx.event
    def set_active_zone(self, zone_key: str) -> None:
        self.active_zone = zone_key

    @rx.event
    def toggle_history_normalise(self) -> None:
        self.history_normalise = not self.history_normalise

    @rx.event(background=True)
    async def run_history(self):
        """Run the MapBiomas trajectory for the currently selected zones.

        Reset first, run, then either fill the result or the error — never both,
        so the chart cannot show a stale trajectory next to a fresh error.
        """
        async with self:
            # plain(), not a shallow dict(...) copy: a shallow copy leaves the
            # nested "features" list — and each feature's "geometry" dict —
            # still wrapped in Reflex's MutableProxy. That is invisible right
            # up until something recurses all the way through it, which
            # Provenance.to_dict() (dataclasses.asdict) does below: asdict's
            # dict/list handling reconstructs each container via type(obj)(),
            # so a still-proxied inner list becomes a call to
            # MutableProxy(items) with no state/field_name, and raises
            # TypeError. zone_objs carries this geometry into every
            # Provenance this app builds (every services/*.py analysis sets
            # `geometry=zones[0].geojson`), so unwrapping once here — every
            # run_* handler below does the same — is what actually closes it
            # off, rather than defending each call site separately.
            zones_geojson = plain(self.zones_geojson) or {}
            zones_meta = list(self.zones or [])
            self.history_running = True
            self.history_error = ""
            self.history_rows = []
            self.history_degraded = False
            self.history_notes = []
            self.history_provenance = {}

        if not zones_meta or not zones_geojson.get("features"):
            async with self:
                self.history_running = False
            return

        try:
            from ..services.mapbiomas_history import land_cover_history
            from ..services.zones import Zone

            # Rebuild Zone objects from state — state holds plain dicts (C2),
            # services rebuild what they need.
            geom_by_key = {
                f["properties"]["zone_key"]: f["geometry"]
                for f in zones_geojson["features"]
            }
            zone_objs = [
                Zone(
                    key=z["zone_key"], label=z["zone_label"], kind=z["zone_kind"],
                    geojson=geom_by_key[z["zone_key"]], area_ha=z["area_ha"],
                    radius_m=z.get("radius_m"),
                )
                for z in zones_meta
                if z["zone_key"] in geom_by_key
            ]

            df, prov = land_cover_history(zone_objs)
        except Exception as exc:                       # noqa: BLE001
            logger.exception("MapBiomas history failed")
            async with self:
                self.history_running = False
                self.history_error = get_translations(
                    getattr(self, "lang", "pt")
                )["erro_trajetoria_mapbiomas"].format(detail=exc)
            return

        async with self:
            self.history_running = False
            self.history_rows = df.to_dict("records") if not df.empty else []
            self.history_degraded = prov.degraded
            self.history_notes = list(prov.notes)
            self.history_provenance = prov.to_dict()
            if df.empty:
                self.history_error = get_translations(
                    getattr(self, "lang", "pt")
                )["erro_mapbiomas_sem_classes"]


class ForestChangeMixin(rx.State, mixin=True):
    """Hansen forest change: dated loss split at registration, undated gain
    kept separate (doc/04-data-sources.md §3)."""

    #: Which turning point the Floresta map layer shows loss *since* —
    #: "2008" (the Forest Code's own reference year) or "registro" (this
    #: property's CAR registration). Not an arbitrary year picker: these two
    #: dates are the ones that actually matter here (doc/04 §3).
    hansen_layer_mode: str = "2008"

    @rx.event
    def set_hansen_layer_mode(self, mode: str | list[str]) -> None:
        # rx.segmented_control passes str | list[str] (see UIMixin.set_lang).
        value = mode[0] if isinstance(mode, list) else mode
        self.hansen_layer_mode = value if value in ("2008", "registro") else "2008"
        return self.__class__.mint_analysis_layer

    hansen_running: bool = False
    hansen_error: str = ""
    hansen_loss_rows: List[Dict[str, Any]] = []
    hansen_gain_ha: float = 0.0
    hansen_has_run: bool = False
    #: Full Provenance.to_dict() — see AnalysisMixin.history_provenance for
    #: why this exists alongside the on-screen fields above.
    hansen_provenance: Dict[str, Any] = {}

    def _period_labels(self) -> Dict[str, str]:
        return charts.hansen_period_labels(getattr(self, "lang", "pt"))

    def _hansen_period_total(self, period: str) -> float:
        return round(sum(
            r["area_ha"] for r in self.hansen_loss_rows
            if r["zone_key"] == self.active_zone and r["period"] == period
        ), 2)

    @rx.var
    def hansen_loss_up_to_2008_ha(self) -> float:
        return self._hansen_period_total("ate_2008")

    @rx.var
    def hansen_loss_2008_to_registration_ha(self) -> float:
        return self._hansen_period_total("2008_ate_registro")

    @rx.var
    def hansen_loss_after_registration_ha(self) -> float:
        return self._hansen_period_total("apos_registro")

    @rx.var(
        cache=True, deps=["active_zone", "hansen_loss_rows", "lang"],
        auto_deps=False,
    )
    def hansen_table_rows(self) -> List[Dict[str, Any]]:
        # Explicit deps: `lang` (via _period_labels' getattr) is invisible to
        # auto-detection — see ImovelMixin.disclosure.
        rows = sorted(
            (r for r in self.hansen_loss_rows if r["zone_key"] == self.active_zone),
            key=lambda r: r["year"],
        )
        labels = self._period_labels()
        return [
            {"year": r["year"], "area_ha": round(r["area_ha"], 2),
             "period_label": labels.get(r["period"], r["period"])}
            for r in rows
        ]

    @rx.var(
        cache=True, deps=["active_zone", "hansen_loss_rows", "lang"],
        auto_deps=False,
    )
    def hansen_figure(self) -> go.Figure:
        # Explicit deps: same getattr blind spot as hansen_table_rows above.
        # Delegates to components.charts.hansen_figure — a plain function, not
        # inlined here, so services/report.py can build the exact same figure
        # off the same rows without importing Reflex state (doc/11 §5).
        rows = [r for r in self.hansen_loss_rows if r["zone_key"] == self.active_zone]
        return charts.hansen_figure(rows, getattr(self, "lang", "pt"))

    @rx.event(background=True)
    async def run_hansen(self):
        from ..services import hansen
        from ..services.zones import Zone

        async with self:
            # plain(), not a shallow dict(...) copy — see _proxy.plain's own
            # docstring and the note on the first use of this pattern above.
            zones_geojson = plain(self.zones_geojson) or {}
            zones_meta = list(self.zones or [])
            registration_year = (getattr(self, "imovel", {}).get("ano_criacao")
                                 or None)
            self.hansen_running = True
            self.hansen_error = ""
        if not zones_meta or not zones_geojson.get("features"):
            async with self:
                self.hansen_running = False
            return

        geom_by_key = {f["properties"]["zone_key"]: f["geometry"]
                      for f in zones_geojson["features"]}
        zone_objs = [
            Zone(key=z["zone_key"], label=z["zone_label"], kind=z["zone_kind"],
                geojson=geom_by_key[z["zone_key"]], area_ha=z["area_ha"])
            for z in zones_meta if z["zone_key"] in geom_by_key
        ]

        try:
            df, gain_ha, prov = hansen.forest_change(
                zone_objs, registration_year=registration_year
            )
        except Exception as exc:                       # noqa: BLE001
            logger.exception("Hansen forest change failed")
            async with self:
                self.hansen_running = False
                self.hansen_error = get_translations(
                    getattr(self, "lang", "pt")
                )["erro_perda_florestal"].format(detail=exc)
            return

        async with self:
            self.hansen_running = False
            self.hansen_has_run = True
            self.hansen_loss_rows = df.to_dict("records") if not df.empty else []
            self.hansen_gain_ha = round(gain_ha, 4)
            self.hansen_provenance = prov.to_dict()


class BiomassMixin(rx.State, mixin=True):
    """ESA CCI Above-Ground Biomass — ten snapshots, gaps drawn as gaps."""

    #: Which snapshot the Biomassa map layer shows. Defaults to the most
    #: recent — the "current state" reading is usually the one someone wants
    #: first; the on-map control offers the other nine.
    biomass_layer_year: int = 2022

    biomass_running: bool = False
    biomass_error: str = ""
    biomass_rows: List[Dict[str, Any]] = []
    #: Full Provenance.to_dict() — see AnalysisMixin.history_provenance.
    biomass_provenance: Dict[str, Any] = {}

    @rx.event
    def set_biomass_layer_year(self, year: str) -> None:
        self.biomass_layer_year = int(year)
        return self.__class__.mint_analysis_layer

    @rx.var
    def biomass_table_rows(self) -> List[Dict[str, Any]]:
        """All ten snapshots for the active zone — compact enough (unlike
        Cobertura's per-class table) to list in full rather than one year."""
        rows = sorted(
            (r for r in self.biomass_rows if r["zone_key"] == self.active_zone),
            key=lambda r: r["year"],
        )
        return [
            {"year": r["year"], "agb_mean_mgha": round(r["agb_mean_mgha"], 1),
             "total_biomass_mg": round(r["total_biomass_mg"], 0)}
            for r in rows
        ]

    @rx.var(
        cache=True, deps=["active_zone", "biomass_rows", "lang"],
        auto_deps=False,
    )
    def biomass_figure(self) -> go.Figure:
        # Explicit deps: same getattr blind spot as hansen_figure above.
        # Delegates to components.charts.biomass_figure — see that mixin's
        # own comment on hansen_figure for why this is a plain function now.
        rows = [r for r in self.biomass_rows if r["zone_key"] == self.active_zone]
        return charts.biomass_figure(rows, getattr(self, "lang", "pt"))

    @rx.event(background=True)
    async def run_biomass(self):
        from ..services import biomass as biomass_svc
        from ..services.zones import Zone

        async with self:
            # plain(), not a shallow dict(...) copy — see _proxy.plain's own
            # docstring and the note on the first use of this pattern above.
            zones_geojson = plain(self.zones_geojson) or {}
            zones_meta = list(self.zones or [])
            self.biomass_running = True
            self.biomass_error = ""
        if not zones_meta or not zones_geojson.get("features"):
            async with self:
                self.biomass_running = False
            return

        geom_by_key = {f["properties"]["zone_key"]: f["geometry"]
                      for f in zones_geojson["features"]}
        zone_objs = [
            Zone(key=z["zone_key"], label=z["zone_label"], kind=z["zone_kind"],
                geojson=geom_by_key[z["zone_key"]], area_ha=z["area_ha"])
            for z in zones_meta if z["zone_key"] in geom_by_key
        ]

        try:
            df, prov = biomass_svc.above_ground_biomass(zone_objs)
        except Exception as exc:                       # noqa: BLE001
            logger.exception("Biomass failed")
            async with self:
                self.biomass_running = False
                self.biomass_error = get_translations(
                    getattr(self, "lang", "pt")
                )["erro_biomassa"].format(detail=exc)
            return

        async with self:
            self.biomass_running = False
            self.biomass_rows = df.to_dict("records") if not df.empty else []
            self.biomass_provenance = prov.to_dict()


class SpotCoverageMixin(rx.State, mixin=True):
    """SPOT 2008 coverage and acquisition dates for the active zone
    (doc/12-spot-2008.md §3) — never a classification, only what was
    photographed and when.
    """

    spot_running: bool = False
    spot_error: str = ""
    spot_summary: Dict[str, Any] = {}
    #: Constraint C3: the coverage summary is a result like any other, so it
    #: keeps its Provenance (services.spot.coverage returns one) instead of
    #: discarding it — an export that shows SPOT dates must say how they were
    #: read.
    spot_provenance: Dict[str, Any] = {}

    @rx.event(background=True)
    async def run_spot_coverage(self):
        from ..services import spot
        from ..services.zones import Zone

        async with self:
            # plain(), not a shallow dict(...) copy — see _proxy.plain's own
            # docstring and the note on the first use of this pattern above.
            zones_geojson = plain(self.zones_geojson) or {}
            zone_key = self.active_zone
            self.spot_running = True
            self.spot_error = ""
            self.spot_summary = {}
            self.spot_provenance = {}
        if not zones_geojson.get("features"):
            async with self:
                self.spot_running = False
            return

        geom_by_key = {f["properties"]["zone_key"]: f["geometry"]
                      for f in zones_geojson["features"]}
        geom = geom_by_key.get(zone_key)
        if geom is None:
            async with self:
                self.spot_running = False
            return

        try:
            summary, prov = await asyncio.to_thread(spot.coverage, geom)
        except Exception as exc:                       # noqa: BLE001
            logger.exception("SPOT coverage failed")
            async with self:
                self.spot_running = False
                self.spot_error = get_translations(
                    getattr(self, "lang", "pt")
                )["erro_spot_cobertura"].format(detail=exc)
            return

        async with self:
            self.spot_running = False
            self.spot_summary = summary
            self.spot_provenance = prov.to_dict()


class ValidacaoMixin(rx.State, mixin=True):
    """SPOT/IBGE vs MapBiomas comparison — a quality-control check against
    reference data, not a new analysis of the property (doc/03-roadmap.md
    Phase 5 addendum). Two modes, one swipe divider on the map either way:

    ``spot_2008``  SPOT imagery (left) vs MapBiomas 2008 classification (right)
    ``ibge_2022``  IBGE Vegetação 2022 (left) vs MapBiomas 2022 (right), plus
                   the bucket-matrix numbers below — IBGE has no imagery to
                   look at, only another classification to check against.
    """

    validacao_mode: str = "spot_2008"
    #: Which SPOT band combination the spot_2008 pairing shows — true colour
    #: or the false-colour near-infrared composite (doc/04-data-sources.md §6:
    #: NIR-in-red is what makes 2008 vegetation legible against pasture).
    #: Meaningless in ibge_2022 mode, where there is no SPOT side to pick.
    spot_band_mode: str = "visual"

    validacao_running: bool = False
    validacao_error: str = ""
    #: Only meaningful for ibge_2022 — spot_2008 is visual-only, nothing to
    #: tabulate (doc/12-spot-2008.md: SPOT is imagery, not a classification).
    validacao_matrix: Dict[str, Any] = {}
    #: Full Provenance.to_dict() — see AnalysisMixin.history_provenance. Also
    #: only meaningful for ibge_2022, same as validacao_matrix.
    validacao_provenance: Dict[str, Any] = {}
    #: Which zone validacao_matrix/validacao_provenance describe — the matrix
    #: itself carries no zone identity, and the active zone can move on
    #: before the next run_validacao (services/exports.py and
    #: services/report.py need to say which zone this was, not assume it is
    #: still the one currently selected).
    validacao_zone_label: str = ""
    #: The same run's joint histogram, kept at leg2_id/mb_class granularity
    #: (not just the 6-bucket matrix) so the on-map legend can show which
    #: classes are actually present, on each side of the swipe, instead of
    #: only the bucketed comparison the tab's own table shows. Already
    #: filtered to the zone validacao_matrix describes — see run_validacao.
    validacao_raw_rows: List[Dict[str, Any]] = []

    @rx.event
    def set_validacao_mode(self, mode: str | list[str]):
        # Plain event, not background — see set_hansen_layer_mode for the
        # same shape. A background handler mutating self.xxx directly outside
        # `async with self:` raises ImmutableStateError; a plain one just
        # writes and returns the next event to chain, which is all this
        # needs (mint_analysis_layer is itself background).
        value = mode[0] if isinstance(mode, list) else mode
        self.validacao_mode = value if value in ("spot_2008", "ibge_2022") else "spot_2008"
        return self.__class__.mint_analysis_layer

    @rx.event
    def set_spot_band_mode(self, mode: str | list[str]):
        value = mode[0] if isinstance(mode, list) else mode
        self.spot_band_mode = value if value in ("visual", "analytic") else "visual"
        return self.__class__.mint_analysis_layer

    @rx.event(background=True)
    async def run_validacao(self):
        """Compute the IBGE-vs-MapBiomas bucket matrix for the active zone.
        A no-op in spot_2008 mode — see class docstring."""
        from ..services import ibge_vegetation as iv
        from ..services.zones import Zone

        async with self:
            if self.validacao_mode != "ibge_2022":
                return
            # plain(), not a shallow dict(...) copy — see _proxy.plain's own
            # docstring and the note on the first use of this pattern above.
            zones_geojson = plain(self.zones_geojson) or {}
            zones_meta = list(self.zones or [])
            zone_key = self.active_zone
            self.validacao_running = True
            self.validacao_error = ""

        if not zones_meta or not zones_geojson.get("features"):
            async with self:
                self.validacao_running = False
            return

        geom_by_key = {f["properties"]["zone_key"]: f["geometry"]
                      for f in zones_geojson["features"]}
        zone_objs = [
            Zone(key=z["zone_key"], label=z["zone_label"], kind=z["zone_kind"],
                geojson=geom_by_key[z["zone_key"]], area_ha=z["area_ha"])
            for z in zones_meta if z["zone_key"] in geom_by_key
        ]

        try:
            df, prov = iv.mapbiomas_comparison(zone_objs)
            matrix = iv.bucket_matrix(df, zone_key)
        except Exception as exc:                       # noqa: BLE001
            logger.exception("IBGE/MapBiomas comparison failed")
            async with self:
                self.validacao_running = False
                self.validacao_error = get_translations(
                    getattr(self, "lang", "pt")
                )["erro_comparacao_ibge"].format(detail=exc)
            return

        zone_label = next(
            (z["zone_label"] for z in zones_meta if z["zone_key"] == zone_key),
            zone_key,
        )
        # Only this zone's rows — mapbiomas_comparison() answers for every
        # zone in zone_objs at once, but the legend (like the matrix table)
        # describes one zone, the one validacao_zone_label names.
        raw_rows = (df[df["zone_key"] == zone_key].to_dict("records")
                   if not df.empty else [])
        async with self:
            self.validacao_running = False
            self.validacao_matrix = matrix
            self.validacao_provenance = prov.to_dict()
            self.validacao_zone_label = zone_label
            self.validacao_raw_rows = raw_rows

    def _validacao_side_classes(
        self, id_field: str, label_map: Dict[int, str], color_map: Dict[int, str],
    ) -> List[Dict[str, Any]]:
        """One side's real classes (colour, label, %) from validacao_raw_rows
        — leg2_id for the IBGE side, mb_class for the MapBiomas side. Rolls
        several combined-histogram rows into one per class (a class shows up
        once per OTHER-side pairing in the raw rows, e.g. every leg2_id that
        ever coincides with several different MapBiomas classes), then caps
        at 8 and sorts largest first, same convention as
        AnalysisMixin.history_table_rows."""
        totals: Dict[int, float] = {}
        for row in self.validacao_raw_rows:
            class_id = int(row[id_field])
            totals[class_id] = totals.get(class_id, 0.0) + float(row["area_ha"])
        total_ha = sum(totals.values()) or 1.0
        out = [
            {
                "class_label": label_map.get(class_id, f"Classe {class_id}"),
                # color_map values are inconsistent between the two callers —
                # config.ibge_vegetation's are bare hex, config.mapbiomas'
                # already carry "#" — so strip first and add it back once.
                "color": f"#{color_map.get(class_id, '999999').lstrip('#')}",
                "area_pct": round(100.0 * area_ha / total_ha, 1),
            }
            for class_id, area_ha in totals.items()
        ]
        out.sort(key=lambda r: r["area_pct"], reverse=True)
        return out[:8]

    @rx.var(cache=True, deps=["validacao_raw_rows", "lang"], auto_deps=False)
    def validacao_ibge_classes(self) -> List[Dict[str, Any]]:
        """The ibge_2022 pairing's left side — real IBGE Vegetação classes
        present in the active zone, coloured by config.ibge_vegetation's own
        grouped web palette (never IBGE's official colours — see that
        module's IBGE_VEG_COLOR_MAP docstring)."""
        return self._validacao_side_classes(
            "leg2_id", ibge_cfg.IBGE_VEG_LABELS_PT, ibge_cfg.IBGE_VEG_COLOR_MAP)

    @rx.var(cache=True, deps=["validacao_raw_rows", "lang"], auto_deps=False)
    def validacao_mb_classes(self) -> List[Dict[str, Any]]:
        """The ibge_2022 pairing's right side — real MapBiomas 2022 classes
        present in the active zone."""
        lang = getattr(self, "lang", "pt")
        labels = mb.MAPBIOMAS_LABELS_EN if lang == "en" else mb.MAPBIOMAS_LABELS_PT
        return self._validacao_side_classes(
            "mb_class", labels, mb.MAPBIOMAS_COLOR_MAP)

    @rx.var(cache=True, deps=["history_rows", "active_zone", "lang"],
            auto_deps=False)
    def validacao_spot_mb_classes(self) -> List[Dict[str, Any]]:
        """The spot_2008 pairing's right side — MapBiomas 2008 (the year the
        SPOT mosaic is paired against), read from whatever the Cobertura
        tab's own history already fetched. Empty until that has run at least
        once — SPOT itself is imagery, nothing to legend on its own side."""
        lang = getattr(self, "lang", "pt")
        class_key = "class_en" if lang == "en" else "class_pt"
        rows = [r for r in self.history_rows_for_zone if r["year"] == 2008]
        total = sum(r["area_ha"] for r in rows) or 1.0
        out = [
            {
                "class_label": r[class_key],
                "color": r["color"],
                "area_pct": round(100.0 * r["area_ha"] / total, 1),
            }
            for r in rows
        ]
        out.sort(key=lambda r: r["area_pct"], reverse=True)
        return out[:8]


class FireMixin(rx.State, mixin=True):
    """MapBiomas Fire Collection 5 (1985-2025) — history, frequency, last fire."""

    fire_running: bool = False
    fire_error: str = ""
    #: One row per zone: fire_history_pct, fire_frequency, fire_last_year, area_ha.
    fire_rows: List[Dict[str, Any]] = []
    #: Long-format rows: zone_key, zone_label, year, fire_pct. One row per
    #: zone per year (1985-2025), 0 for years with no fire detected — the
    #: same shape AnalysisMixin.history_rows uses for the Cobertura chart.
    fire_annual_rows: List[Dict[str, Any]] = []
    #: Full Provenance.to_dict() — see AnalysisMixin.history_provenance.
    fire_provenance: Dict[str, Any] = {}

    @rx.var
    def fire_table_rows(self) -> List[Dict[str, Any]]:
        """Fire statistics for the active zone."""
        rows = [r for r in self.fire_rows if r["zone_key"] == self.active_zone]
        return [
            {
                "fire_history_pct": round(r["fire_history_pct"], 1),
                "fire_frequency": r["fire_frequency"],
                "fire_last_year": r.get("fire_last_year") or "—",
            }
            for r in rows
        ]

    @rx.var(
        cache=True,
        deps=["fire_annual_rows", "active_zone", "lang"],
        auto_deps=False,
    )
    def fire_figure(self) -> go.Figure:
        """One bar per year (1985-2025) — the % of the zone that burned that
        year, 0 where MapBiomas detected no fire. Same idea as the Cobertura
        trajectory chart, but per-year burned share instead of class area.
        Delegates to components.charts.fire_figure — see the ForestChangeMixin
        comment on hansen_figure for why this is a plain function now."""
        rows = [r for r in self.fire_annual_rows if r["zone_key"] == self.active_zone]
        return charts.fire_figure(rows, getattr(self, "lang", "pt"))

    @rx.event(background=True)
    async def run_fire(self):
        from ..services import fire as fire_svc
        from ..services.zones import Zone

        async with self:
            # plain(), not a shallow dict(...) copy — see _proxy.plain's own
            # docstring and the note on the first use of this pattern above.
            zones_geojson = plain(self.zones_geojson) or {}
            zones_meta = list(self.zones or [])
            self.fire_running = True
            self.fire_error = ""

        if not zones_meta or not zones_geojson.get("features"):
            async with self:
                self.fire_running = False
            return

        geom_by_key = {f["properties"]["zone_key"]: f["geometry"]
                      for f in zones_geojson["features"]}
        zone_objs = [
            Zone(key=z["zone_key"], label=z["zone_label"], kind=z["zone_kind"],
                geojson=geom_by_key[z["zone_key"]], area_ha=z["area_ha"])
            for z in zones_meta if z["zone_key"] in geom_by_key
        ]

        try:
            summary_df, annual_df, prov = fire_svc.fire_analysis(zone_objs)
            summary_rows = summary_df.to_dict("records")
            annual_rows = annual_df.to_dict("records")
        except Exception as exc:
            logger.exception("Fire analysis failed")
            async with self:
                self.fire_running = False
                self.fire_error = get_translations(
                    getattr(self, "lang", "pt")
                )["erro_fogo"].format(detail=exc)
            return

        async with self:
            self.fire_running = False
            self.fire_rows = summary_rows
            self.fire_annual_rows = annual_rows
            self.fire_provenance = prov.to_dict()
