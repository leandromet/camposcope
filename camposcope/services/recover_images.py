"""The images behind the squares of the "Recuperar" page, one at a time.

They only exist around the open property and only when the map is close (``MIN_ZOOM``): each tile is work
for Earth Engine, and a whole country of them would answer nothing here. Blocking: run off the event loop.
"""

from __future__ import annotations

from typing import Any, Dict, List, Mapping, Optional

from ..config import mapbiomas as mb
from . import clear_scene, layers, spot
from .ee_client import get_ee
from .recover import YEAR, YEAR_LAW

#: Below this the map asks for no tile of these images.
MIN_ZOOM = 10
#: How far around the property they reach, in degrees (some 10 km).
AROUND = 0.1
CUTOFF = "2008-07-22"

IMAGES = ("spot", "spot_nir", "landsat", "sentinel", "cover_2008", "cover_now", "loss")
_SPOT = {"spot": "spot_2008_visual", "spot_nir": "spot_2008_analytic"}
_COVER = {"cover_2008": YEAR_LAW, "cover_now": YEAR}


def frame(geojson: Mapping[str, Any]) -> List[List[float]]:
    from shapely.geometry import shape

    west, south, east, north = shape(dict(geojson)).bounds
    return [[south - AROUND, west - AROUND], [north + AROUND, east + AROUND]]


def _classes(year: int, geojson: Mapping[str, Any]) -> List[int]:
    """MapBiomas classes in the property, the largest first."""
    import ee

    image = layers.mapbiomas_year_image(year).rename("c")
    counts = image.reduceRegion(ee.Reducer.frequencyHistogram(), ee.Geometry(dict(geojson)), 30,
                                bestEffort=True, maxPixels=1e8).getInfo().get("c") or {}
    return [int(float(c)) for c, _n in sorted(counts.items(), key=lambda x: -x[1]) if int(float(c)) in mb.MAPBIOMAS_COLOR_MAP]


def _scene(key: str, geojson: Mapping[str, Any]) -> Optional[Dict[str, Any]]:
    """The clearest recent Sentinel-2 day, or the last clear Landsat day up to 22 July 2008."""
    if key == "sentinel":
        return clear_scene.latest(dict(geojson))
    return clear_scene.latest(dict(geojson), "landsat", until=CUTOFF)


def build(key: str, geojson: Mapping[str, Any]) -> Dict[str, Any]:
    """``spec`` for the map, and what its caption needs. ``empty`` when there is no image of the place."""
    if key not in IMAGES:
        raise ValueError(key)
    get_ee()
    out: Dict[str, Any] = {"spec": None, "empty": False}
    if key in _SPOT:
        seen = spot.coverage(dict(geojson))[0]
        if not seen["has_coverage"]:
            return {**out, "empty": True}
        out.update(first=seen["date_min"], last=seen["date_max"], covered=seen["covered_pct"])
        spec = layers.ee_basemap_spec(_SPOT[key])
    elif key in _COVER:
        spec = layers.mapbiomas_year_spec(_COVER[key])
        out["classes"] = _classes(_COVER[key], geojson)
    elif key == "loss":
        spec = layers.hansen_change_spec(YEAR_LAW + 1)
    else:
        scene = _scene(key, geojson)
        if not scene:
            return {**out, "empty": True}
        out.update(first=scene["date"], last=scene["date"], satellite=scene["satellite"])
        spec = clear_scene.scene_spec(scene, dict(geojson))
    if not spec:
        raise RuntimeError(f"no tiles for {key}")
    out["spec"] = {**spec, "id": f"image:{key}", "opacity": 1.0, "z_index": 5, "min_zoom": MIN_ZOOM,
                   "bounds": frame(geojson), "class_name": "rec-image"}
    return out


__all__ = ["IMAGES", "MIN_ZOOM", "build", "frame"]
