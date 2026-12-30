"""Species for the "Recuperar" page (doc/15-recuperar-pra-cra.md).

Plants: recorded near the property in GBIF, and only those the official list, *Flora e Funga do
Brasil*, gives as native to both the state and the biome. Animals: recorded near it, of families that
eat fruit and spread seeds. Both are records, not a survey: a place nobody visited has none.

The official list is read species by species from GBIF's copy of it, and kept in memory, so a second
property of the same region asks for little.
"""

from __future__ import annotations

import json
import logging
import re
import threading
from concurrent.futures import ThreadPoolExecutor
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple

import requests
from pyproj import Transformer
from shapely.geometry import shape
from shapely.ops import transform

from ..config import gbif as gc
from .gbif_species import _zone_wkt
from .zones import WGS84

logger = logging.getLogger(__name__)

API = "https://api.gbif.org/v1"
#: "Flora e Funga do Brasil - Lista Oficial", CC BY 4.0.
FLORA = "aacd816d-662c-49d2-ad1a-97e66e2a2908"
#: Kilometres around the property: the second is used when the first has too few plants.
RADII_KM = (10, 50)
#: Fewer trees and smaller plants than this and the search goes to the wider circle.
ENOUGH = 12
#: How many of the most recorded plants are looked up in the official list.
LOOK_UP = 120
SHOWN = 12

#: Families in which eating fruit and spreading seeds is the rule, not the exception.
SEED_FAMILIES = {
    "Ramphastidae": "bird", "Cracidae": "bird", "Cotingidae": "bird", "Pipridae": "bird", "Turdidae": "bird",
    "Trogonidae": "bird", "Dasyproctidae": "mammal", "Cuniculidae": "mammal", "Tapiridae": "mammal",
    "Atelidae": "mammal",
}
#: Biomes where much of the native vegetation has few trees, or none.
OPEN_BIOMES = ("Pampa", "Cerrado", "Pantanal", "Caatinga")

_pool = ThreadPoolExecutor(max_workers=16, thread_name_prefix="cs-flora")
_lock = threading.Lock()
_flora: Dict[str, Optional[Dict[str, Any]]] = {}
_names: Dict[str, str] = {}
_families: Dict[str, str] = {}


_session = requests.Session()
_session.headers["User-Agent"] = "camposcope/0.1 (+https://camposcope.umaterra.com.br)"
_session.mount("https://", requests.adapters.HTTPAdapter(pool_maxsize=16))


def _get(path: str, params: Any = None) -> Dict[str, Any]:
    r = _session.get(f"{API}/{path}", params=params, timeout=(5, 12))
    r.raise_for_status()
    return r.json()


def _json(text: Any) -> Dict[str, Any]:
    """The official list keeps small JSON objects inside text fields."""
    try:
        value = json.loads(text or "{}")
    except ValueError:
        return {}
    return value if isinstance(value, dict) else {}


def portuguese_name(rows: Sequence[Mapping[str, Any]]) -> str:
    """Up to two: the first in the list is not always the one people know."""
    names = [re.sub("-{2,}", "-", str(r.get("vernacularName") or "").strip().lower())
             for r in rows if r.get("language") == "por"]
    return ", ".join(list(dict.fromkeys(n for n in names if n))[:2])


def plant_form(life_forms: Sequence[str], habitats: Sequence[str] = ("Terrícola",)) -> str:
    """tree, small (shrubs, grasses and other herbs) or "" for what does not grow on the ground."""
    if "Terrícola" not in habitats:
        return ""
    if set(life_forms) & {"Árvore", "Palmeira"}:
        return "tree"
    return "small" if set(life_forms) & {"Arbusto", "Subarbusto", "Erva", "Bambu"} else ""


def _flora_entry(key: str) -> Optional[Dict[str, Any]]:
    """What the official list says of a species, or None when it is not there."""
    with _lock:
        if key in _flora:
            return _flora[key]
    found = _get(f"species/{key}/related", {"datasetKey": FLORA}).get("results") or []
    entry = None
    if found:
        best = next((r for r in found if r.get("taxonomicStatus") == "ACCEPTED"), found[0])
        own = best.get("acceptedKey") or best["key"]
        profile = _get(f"species/{own}/speciesProfiles").get("results") or [{}]
        says = _json(profile[0].get("lifeForm"))
        form = plant_form(says.get("lifeForm") or [], says.get("habitat") or ["Terrícola"])
        entry = {"form": form, "name": best.get("canonicalName") or "", "family": best.get("family") or ""}
        if form:                               # the rest is only needed for what can be shown
            places = [d for d in _get(f"species/{own}/distributions", {"limit": 100}).get("results") or []
                      if d.get("establishmentMeans") == "NATIVE"]
            entry["states"] = {str(d.get("locationId") or "")[-2:] for d in places}
            entry["biomes"] = {b for d in places for b in _json(d.get("remarks")).get("phytogeographicDomain") or []}
            entry["common"] = portuguese_name(_get(f"species/{own}/vernacularNames", {"limit": 50}).get("results") or [])
    with _lock:
        _flora[key] = entry
    return entry


def native_here(entry: Optional[Mapping[str, Any]], uf: str, biome: str) -> bool:
    return bool(entry and entry["form"] and uf in entry["states"] and biome in entry["biomes"])


def varied(rows: Sequence[Mapping[str, Any]]) -> List[Any]:
    """One species of each genus, the most recorded: a single specialist can fill a place with one genus."""
    first: Dict[str, Any] = {}
    for row in rows:
        first.setdefault(str(row["name"]).split(" ")[0], row)
    return list(first.values())


def _facet(wkt: str, limit: int, **filters: Any) -> List[Tuple[str, int]]:
    params: List[Tuple[str, str]] = [
        ("country", gc.COUNTRY), ("has_coordinate", "true"), ("has_geospatial_issue", "false"),
        ("occurrenceStatus", "PRESENT"), ("geometry", wkt), ("limit", "0"),
        ("facet", "speciesKey"), ("facetLimit", str(limit))]
    for name, value in filters.items():
        params += [(name, str(v)) for v in (value if isinstance(value, (list, tuple)) else [value])]
    facets = _get("occurrence/search", params).get("facets") or [{}]
    return [(c["name"], c["count"]) for c in facets[0].get("counts") or []]


def _family_key(name: str) -> str:
    if name not in _families:
        _families[name] = str(_get("species/match", {"name": name, "rank": "FAMILY", "kingdom": "Animalia",
                                                     "strict": "true"})["usageKey"])
    return _families[name]


def _around(geojson: Mapping[str, Any], km: int, crs) -> str:
    there = Transformer.from_crs(WGS84, crs, always_xy=True).transform
    back = Transformer.from_crs(crs, WGS84, always_xy=True).transform
    ring = transform(there, shape(dict(geojson)).convex_hull).buffer(km * 1000, quad_segs=6)
    return _zone_wkt(shape(json.loads(json.dumps(transform(back, ring).__geo_interface__),
                                      parse_float=lambda v: round(float(v), 4)))) or ""


def _plants(wkt: str, uf: str, biome: str) -> Dict[str, Any]:
    rows = _facet(wkt, LOOK_UP, kingdomKey=6)
    out: Dict[str, List[Dict[str, Any]]] = {"tree": [], "small": []}
    failed = 0
    jobs = [(count, _pool.submit(_flora_entry, key)) for key, count in rows]
    for count, job in jobs:
        try:
            entry = job.result()
        except Exception as exc:               # noqa: BLE001 - one species missing is not the list missing
            logger.warning("A species was not found in the official list: %s", exc)
            failed += 1
            continue
        if native_here(entry, uf, biome):
            out[entry["form"]].append({"name": entry["name"], "common": entry["common"],
                                       "family": entry["family"], "records": count})
    if rows and failed > len(rows) / 2:
        raise RuntimeError("the official list did not answer")
    return {**out, "seen": len(rows)}


def _animal(key: str, count: int) -> Dict[str, Any]:
    with _lock:
        known = _names.get(key)
    if known is None:
        info = _get(f"species/{key}")
        known = json.dumps({
            "name": info.get("canonicalName") or "", "family": info.get("family") or "",
            "common": portuguese_name(_get(f"species/{key}/vernacularNames", {"limit": 200}).get("results") or [])})
        with _lock:
            _names[key] = known
    row = json.loads(known)
    return {**row, "records": count, "kind": SEED_FAMILIES.get(row["family"], "")}


def _animals(wkt: str) -> List[Dict[str, Any]]:
    keys = list(_pool.map(_family_key, SEED_FAMILIES))
    rows = _facet(wkt, SHOWN, familyKey=keys)
    return list(_pool.map(lambda r: _animal(*r), rows))


def build(geojson: Mapping[str, Any], uf: str, biome: str, crs) -> Dict[str, Any]:
    """Plants native to the state and biome, and seed-spreading animals, recorded nearby."""
    out: Dict[str, Any] = {}
    for km in RADII_KM:
        wkt = _around(geojson, km, crs)
        plants = _plants(wkt, uf, biome)
        if biome not in OPEN_BIOMES:
            plants["small"] = []               # in a forest it is the trees that bring the rest back
        out = {"km": km, "tree": varied(plants["tree"])[:SHOWN], "small": varied(plants["small"])[:SHOWN]}
        if len(out["tree"]) + len(out["small"]) >= ENOUGH:
            break
    out["animals"] = _animals(wkt)
    out["open"] = biome in OPEN_BIOMES
    return out


__all__ = ["build", "native_here", "varied", "plant_form", "portuguese_name", "OPEN_BIOMES", "SEED_FAMILIES"]
