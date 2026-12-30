"""Finding a property, and the cadastral record once found.

The three entry gestures of doc/08-ui-ux.md §2 all land here and all produce the
same thing: a selected ``cod_imovel`` and its record. None is privileged.

Constraint **C4** lives in this mixin as much as in the components: nothing here
derives a verdict, a score or a colour from ``condicao`` or ``status_imovel``.
The fields are carried and displayed verbatim.
"""

from __future__ import annotations

import asyncio
import copy
import logging
from typing import Any, Dict, List

import reflex as rx

from ..config import sicar as vocab
from ..services import sicar
from ..services import zones as zones_svc
from ..services.sicar import SicarError
from ..translations import get_translations

logger = logging.getLogger(__name__)


#: Every per-property result a tab holds, with its empty value. All but
#: Cobertura are computed on demand ("Calcular"), and each tab used to clear
#: only its own fields when re-run — so after choosing another property the
#: previous one's Hansen/biomass/fire/landscape/validation/Sankey/SPOT/GBIF
#: numbers stayed in state, and the ODS and HTML exports (state/_export.py
#: _gather) shipped them under the *new* property's identity. Cleared in one
#: place, on every change of property (_adopt, _adopt_square).
#: Cobertura's own fields are left to run_history, which _adopt always chains.
PROPERTY_RESULT_DEFAULTS: Dict[str, Any] = {
    "car_offline": False, "car_offline_closed": False,
    "recover_problem": "", "recover_data": {}, "recover_picture": {}, "recover_pct": 0.0,
    "recover_species": {}, "recover_species_problem": False,
    "recover_image": "", "recover_images": {}, "recover_image_failed": False,
    "hansen_error": "", "hansen_loss_rows": [], "hansen_gain_ha": 0.0,
    "hansen_has_run": False, "hansen_provenance": {},
    "biomass_error": "", "biomass_rows": [], "biomass_provenance": {},
    "spot_error": "", "spot_summary": {}, "spot_provenance": {},
    "validacao_error": "", "validacao_matrix": {}, "validacao_provenance": {},
    "validacao_zone_label": "", "validacao_raw_rows": [],
    "fire_error": "", "fire_rows": [], "fire_annual_rows": [], "fire_provenance": {},
    "landscape_error": "", "landscape_rows": [], "landscape_provenance": {},
    "connectivity_error": "", "connectivity_degraded": False,
    "connectivity_rows": [], "connectivity_provenance": {},
    "sankey_error": "", "sankey_transitions": {}, "sankey_provenance": {},
    "sankey_zone_label": "", "multi_stage_error": "", "_multi_stage_stages": [],
    "gbif_error": "", "gbif_export_error": "", "gbif_zone_rows": [],
    "scene_view": "", "scene_running": False, "scene_note": "", "scene_old": {}, "scene_new": {},
    "scene_specs": {}, "_scene_area": "",
    "heat_running": False, "heat_failed": False, "heat_rows": [], "heat_provenance": {},
    "sheet_busy": False, "sheet_failed": False,
    "land_2008": {}, "land_2008_busy": False, "land_2008_failed": False,
    "share_image_busy": "", "share_image_failed": False, "share_image_named": False,
}


class ImovelMixin(rx.State, mixin=True):
    """Search state and the selected cadastral record."""

    # --- search ----------------------------------------------------------
    search_mode: str = "codigo"            # "codigo" | "mapa" | "municipio"
    code_input: str = ""
    search_uf: str = "MT"
    search_municipio_ibge: str = ""

    searching: bool = False
    #: A cadastral failure is shown on its own, and never blocks the rest of the
    #: page (doc/08-ui-ux.md §6).
    sicar_error: str = ""

    #: Populated when a click hits more than one registration. Overlapping
    #: registrations are the normal state of a self-declared cadastre, so this
    #: is a first-class UI state, not an error path (decision D7).
    candidates: List[Dict[str, Any]] = []

    #: The CAR did not answer the click, so the area shown is the 500 ha square,
    #: and there may well be a property there.
    car_offline: bool = False
    car_offline_closed: bool = False

    # --- the município browser (doc/05 §5.4) ------------------------------
    #: One page of a município's registrations, geometry-less. Geometry arrives
    #: only when a row is chosen, through ``by_code``.
    municipio_list: List[Dict[str, Any]] = []
    municipio_total: int = 0
    municipio_page: int = 0
    municipio_page_size: int = 25
    loading_list: bool = False

    # --- the selected record ---------------------------------------------
    imovel: Dict[str, Any] = {}
    imovel_geojson: Dict[str, Any] = {}

    @rx.var
    def has_imovel(self) -> bool:
        """Whether *any* analysis area is selected — a real CAR record or a
        synthetic 500 ha square (``_adopt_square``, decision mirrored from
        the Canada page's ``has_parcel``). Kept the same name every existing
        call site already reads (``results_panel()``, ``cadastral_card()``,
        exports, the map legend, ``mint_analysis_layer``) rather than
        renamed to something like ``has_analysis_area`` — every one of them
        means "is there something to analyse", true for a square too.
        Checks the whole dict rather than ``cod_imovel`` specifically, since
        the square tier leaves that field blank (no real code exists) but
        still populates every other key — see ``_adopt_square``."""
        return bool(self.imovel)

    @rx.var(cache=True, deps=["lang"], auto_deps=False)
    def disclosure(self) -> str:
        """The C4 statement. Permanent, non-dismissible, one source of truth.

        ``deps=["lang"]`` is required, not decorative: Reflex's default
        ``@rx.var`` is cached, and its auto-dependency tracker finds
        dependencies by statically scanning the function body for literal
        ``self.<attr>`` accesses. ``lang`` lives on a sibling mixin
        (UIMixin), so it is read via ``getattr(self, "lang", ...)`` for
        Pyright's benefit — a pattern the tracker cannot see through. Without
        an explicit dep, this var computes once (whatever ``lang`` happened
        to be at the time) and never again, which is exactly the bug this
        fixes: switching language left the disclosure text stuck on
        whichever one was active when a property was first loaded.
        """
        return (vocab.DISCLOSURE_EN if getattr(self, "lang", "pt") == "en"
                else vocab.DISCLOSURE_PT)

    # --- gestures --------------------------------------------------------
    @rx.event
    def set_search_mode(self, mode: str | list[str]) -> None:
        # See UIMixin.set_lang for why this accepts a list too.
        self.search_mode = mode[0] if isinstance(mode, list) else mode
        self.sicar_error = ""
        self.candidates = []

    @rx.event
    def set_code_input(self, value: str) -> None:
        self.code_input = value

    @rx.event
    def set_search_uf(self, uf: str) -> None:
        self.search_uf = uf

    @rx.event(background=True)
    async def search_by_code(self):
        """Gesture 1 — paste a code.

        Validation happens locally first, so a malformed paste fails instantly
        and no request reaches the public service (C5).
        """
        async with self:
            self.sicar_error = ""
            self.candidates = []
            raw = self.code_input.strip()
            if not raw:
                return
            self.searching = True

        try:
            record = await asyncio.to_thread(sicar.by_code, raw)
        except (ValueError, SicarError) as exc:
            async with self:
                self.searching = False
                self.sicar_error = str(exc)
            return

        async with self:
            self.searching = False
            self._adopt(record)
        # Expands the mobile sheet from its default "half" toward a view of
        # the freshly-adopted property, mirroring the map-app convention of
        # a selection opening its own detail sheet rather than leaving the
        # user to notice and drag it up themselves. A no-op on desktop, a
        # no-op if the sheet is already open wider than "half", and — see
        # `pages/index.py::_SHEET_SCRIPT`'s `window.__csSheetNudgeOpen` —
        # a no-op past the very first property this session, so it stops
        # fighting a deliberate later resize.
        return [self.__class__.run_history, self.__class__.mint_analysis_layer,
               self.__class__.write_address, self.__class__.load_overlaps,
               self.__class__.run_recover,
               rx.call_script("window.__csSheetNudgeOpen && window.__csSheetNudgeOpen()")]

    @rx.event(background=True)
    async def select_at_point(self, lat: float, lon: float):
        """Gesture 2 — click the map.

        The UF is resolved locally before the query (decision D5): guessing wrong
        returns an empty result that looks exactly like "no property here".
        """
        from ..services.uf_lookup import uf_for_point

        async with self:
            self.sicar_error = ""
            self.candidates = []
            self.searching = True

        uf = uf_for_point(lat, lon)
        if uf is None:
            async with self:
                self.searching = False
                self.sicar_error = get_translations(self.lang)["erro_fora_brasil"]
            return

        try:
            found = await asyncio.to_thread(sicar.at_point, lat, lon, uf)
            offline = False
        except SicarError as exc:
            logger.warning("CAR did not answer a map click: %s", exc)
            found, offline = [], True

        async with self:
            self.searching = False
            if found:
                # Several registrations can cover the point. Whoever clicked cannot
                # know which to choose, so the first (the largest) opens and the map
                # comes closer; the others stay on offer (decision D7).
                self._adopt(found[0])
                self.candidates = [self._summary(i) for i in found] if len(found) > 1 else []
            else:
                # Nothing registered here — fall through to the synthetic
                # square tier rather than surfacing an error; see
                # `_adopt_square`'s own docstring.
                self._adopt_square(lat, lon)
                self.car_offline = offline

        # Expands the mobile sheet from its default "half" toward a view of
        # the freshly-adopted area, mirroring the map-app convention of a
        # selection opening its own detail sheet rather than leaving the
        # user to notice and drag it up themselves. A no-op on desktop, a
        # no-op if the sheet is already open wider than "half", and — see
        # `pages/index.py::_SHEET_SCRIPT`'s `window.__csSheetNudgeOpen` —
        # a no-op past the very first selection this session, so it stops
        # fighting a deliberate later resize.
        return [self.__class__.run_history, self.__class__.mint_analysis_layer,
               self.__class__.write_address, self.__class__.load_overlaps,
               self.__class__.run_recover,
               rx.call_script(
                   "window.__csSheetNudgeOpen && window.__csSheetNudgeOpen()")]

    @rx.event
    def retry_car(self):
        """Ask the CAR again about the place of the square."""
        sicar.forget_outage()
        if len(self.address_point) == 2:
            return self.__class__.select_at_point(*self.address_point)
        return None

    @rx.event
    def close_offline(self) -> None:
        self.car_offline_closed = True

    @rx.event
    def dismiss_candidates(self) -> None:
        """Close the offer: the open property stays."""
        self.candidates = []

    @rx.event(background=True)
    async def choose_candidate(self, cod_imovel: str):
        """Open another of the registrations offered. The offer stays, to come back.
        The municipality list uses this too: a property that was not offered ends the offer."""
        async with self:
            self.searching = True
            if all(c["cod_imovel"] != cod_imovel for c in self.candidates):
                self.candidates = []
        try:
            record = await asyncio.to_thread(sicar.by_code, cod_imovel)
        except (ValueError, SicarError) as exc:
            async with self:
                self.searching = False
                self.sicar_error = str(exc)
            return
        async with self:
            self.searching = False
            self._adopt(record)
        # Expands the mobile sheet from its default "half" toward a view of
        # the freshly-adopted property, mirroring the map-app convention of
        # a selection opening its own detail sheet rather than leaving the
        # user to notice and drag it up themselves. A no-op on desktop, a
        # no-op if the sheet is already open wider than "half", and — see
        # `pages/index.py::_SHEET_SCRIPT`'s `window.__csSheetNudgeOpen` —
        # a no-op past the very first property this session, so it stops
        # fighting a deliberate later resize.
        return [self.__class__.run_history, self.__class__.mint_analysis_layer,
               self.__class__.write_address, self.__class__.load_overlaps,
               self.__class__.run_recover,
               rx.call_script("window.__csSheetNudgeOpen && window.__csSheetNudgeOpen()")]

    @rx.var
    def municipio_pages(self) -> int:
        if not self.municipio_total:
            return 0
        return -(-self.municipio_total // self.municipio_page_size)

    @rx.var
    def municipio_page_label(self) -> str:
        if not self.municipio_total:
            return ""
        return f"página {self.municipio_page + 1} de {self.municipio_pages}"

    @rx.event(background=True)
    async def load_municipio_list(self):
        """Fetch one page of a município's registrations.

        Two SICAR calls: a ``resultType=hits`` count (header only, free) and one
        page with the geometry excluded via ``propertyName`` — the difference
        between kilobytes and megabytes (doc/05 §5.4).
        """
        async with self:
            uf = self.search_uf
            code = self.search_municipio_ibge
            page = self.municipio_page
            size = self.municipio_page_size
            self.loading_list = True
            self.sicar_error = ""
        if not (uf and code):
            async with self:
                self.loading_list = False
            return

        try:
            total = await asyncio.to_thread(sicar.count_in_municipio, uf, int(code))
            rows = await asyncio.to_thread(
                sicar.list_in_municipio, uf, int(code), page=page, page_size=size)
        except (ValueError, SicarError) as exc:
            async with self:
                self.loading_list = False
                self.sicar_error = str(exc)
            return

        async with self:
            self.loading_list = False
            self.municipio_total = total
            self.municipio_list = [self._summary(r) for r in rows]

    @rx.event
    def next_municipio_page(self):
        if self.municipio_page + 1 < self.municipio_pages:
            self.municipio_page += 1
            return self.__class__.load_municipio_list

    @rx.event
    def prev_municipio_page(self):
        if self.municipio_page > 0:
            self.municipio_page -= 1
            return self.__class__.load_municipio_list

    # --- internals -------------------------------------------------------
    @staticmethod
    def _summary(record: sicar.Imovel) -> Dict[str, Any]:
        """What the chooser shows for one candidate — no geometry."""
        return {
            "cod_imovel": record.cod_imovel,
            "area_declarada_ha": record.area_declarada_ha,
            "condicao": record.condicao or "",
            "status_imovel": record.status_imovel,
            "dat_criacao": record.dat_criacao or "",
            "municipio": record.municipio,
        }

    def _clear_property_results(self) -> None:
        """Forget every result computed for the previous property — see
        PROPERTY_RESULT_DEFAULTS. setattr because the fields live on sibling
        mixins (same cross-mixin reasoning as the getattr(self, "lang")
        pattern); fresh copies so no two properties share a list object."""
        for field, empty in PROPERTY_RESULT_DEFAULTS.items():
            setattr(self, field, copy.copy(empty))

    def _adopt(self, record: sicar.Imovel) -> None:
        """Make this record the selected property and rebuild the zones.

        The geometry goes to ``imovel_geojson`` as a plain dict — constraint C2:
        no ``ee.Geometry`` ever reaches state.
        """
        self.imovel = {
            "kind": "imovel",
            "cod_imovel": record.cod_imovel,
            "uf": record.uf,
            "municipio": record.municipio,
            "cod_municipio_ibge": record.cod_municipio_ibge,
            "area_declarada_ha": record.area_declarada_ha,
            "m_fiscal": record.m_fiscal,
            "tipo_imovel": record.tipo_imovel,
            "status_imovel": record.status_imovel,
            "condicao": record.condicao or "",
            "dat_criacao": record.dat_criacao or "",
            "data_atualizacao": record.data_atualizacao or "",
            "ano_criacao": record.ano_criacao or 0,
            "queried_at": record.queried_at,
            "coordinates": "",
        }
        self._clear_property_results()
        self.imovel_geojson = record.geometry or {}
        self.address_point = zones_svc.centroid(self.imovel_geojson)
        self.build_zones()          # provided by ZonesMixin
        # Selecting a new property IS a request to look somewhere else, so this
        # is the one sanctioned viewport move (LayersMixin.frame_geometry).
        # Constraint C1 forbids the map moving for a layer toggle or a year
        # change — not for this.
        self.frame_geometry(self.imovel_geojson)
        self.active_zone = "imovel"

    def _adopt_square(self, lat: float, lon: float) -> None:
        """The floor tier: a synthetic 500 ha square, never fetched from
        anywhere and never failing — the Brazil-page counterpart of the
        Canada page's own ``_adopt_square`` (``canada/state/_parcel.py``).
        A click with no CAR registration underneath it still has real
        land-cover, forest and biomass signal to show, so this is what
        ``select_at_point`` falls through to instead of surfacing an error.
        ``cod_imovel`` stays blank — there is no register behind this, and
        the card says so explicitly (``components/cadastro.py::
        _square_card``)."""
        from ..services.zones import synthetic_square_geojson

        geojson = synthetic_square_geojson(lat, lon, area_ha=500.0)
        self.imovel = {
            "kind": "square",
            "cod_imovel": "",
            "uf": "",
            "municipio": "",
            "cod_municipio_ibge": "",
            "area_declarada_ha": 500.0,
            "m_fiscal": 0,
            "tipo_imovel": "",
            "status_imovel": "",
            "condicao": "",
            "dat_criacao": "",
            "data_atualizacao": "",
            "ano_criacao": 0,
            "queried_at": "",
            "coordinates": f"{lat:.4f}, {lon:.4f}",
        }
        self._clear_property_results()
        self.imovel_geojson = geojson
        self.address_point = [round(lat, 5), round(lon, 5)]
        self.build_zones()
        self.frame_geometry(self.imovel_geojson)
        self.active_zone = "imovel"
