"""One real day of satellite imagery over a property: the oldest clear one and the newest.

A yearly mix blends many days; one date is easier to defend, and two dates of the same season can be
compared. Each day is scored for cloud, snow and shadow INSIDE the area looked at (the property and
its first ring), not over the whole scene: a scene that is half cloud can be clear over one farm.
The method and its thresholds come from the image pairs of the UmaTerra stories; the archives' own
cloud and shadow marks are added, because thin cloud and smoke pass the brightness test.

* oldest: Landsat 5 and 7, Collection 2 surface reflectance, 1984-2002 (Landsat 7 lost part of
  every scene from May 2003). It is chosen first, because the old archive is the scarce one.
* newest: Sentinel-2 surface reflectance, the last three years, within a month of the oldest.

Two requests to Earth Engine in the usual case, only when the reader asks, and kept in memory.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import logging
import math
import threading
from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Optional, Sequence, Tuple

from ..config.settings import EE_TILE_SCALE
from ..report_kit.text import fmt_date
from .ee_client import get_ee
from .tiles import get_tile_url

logger = logging.getLogger(__name__)

SCALE_M = 90
MAX_SCENES = 60
MAX_JOINED_DAYS = 12
MAX_PIXELS_PER_DAY = 20_000
#: The least of the area a day must show, and the most of it that cloud or shadow may cover.
MIN_SEEN, MAX_CLOUD, MAX_SHADOW = 0.9995, 0.02, 0.05
SNOW_NOTE = 0.10
OLD_SPANS = ((1984, 1990), (1991, 2002))
ATTRIBUTION = {"landsat": "USGS/NASA Landsat, Collection 2", "sentinel": "Copernicus Sentinel-2 (ESA)"}


@dataclass(frozen=True)
class Scene:
    """A day, and enough to draw it again."""

    date: str                      # ISO
    satellite: str                 # "Landsat 5", "Sentinel-2"
    family: str                    # "landsat" | "sentinel"
    snow: float

    def to_dict(self) -> Dict[str, Any]:
        return {**asdict(self), "date_pt": fmt_date(self.date, "pt"), "date_en": fmt_date(self.date, "en"),
                "snowy": self.snow >= SNOW_NOTE}


def area_of(zones_geojson: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """The property and its first ring, as one shape; a small parcel alone is a handful of pixels."""
    from shapely.geometry import mapping, shape
    from shapely.ops import unary_union

    features = (zones_geojson or {}).get("features") or []
    if not features:
        return None
    joined = unary_union([shape(f["geometry"]).buffer(0) for f in features[:2]])
    return mapping(joined.simplify(0.0001))


def area_key(area: Optional[Dict[str, Any]]) -> str:
    return hashlib.sha1(json.dumps(area, sort_keys=True).encode()).hexdigest()[:16] if area else ""


# --------------------------------------------------------------------------- #
# Choosing the day (plain Python, tested without Earth Engine)
# --------------------------------------------------------------------------- #
def _score(day: Dict[str, Any], newest: bool, this_year: int) -> float:
    year = int(day["date"][:4])
    age = 0.02 * (this_year + 1 - year) if newest else 0.012 * (year - 1984)
    haze = max(0.0, day["haze"] - 0.03) * (day["snow"] < 0.05)
    return 6 * day["cloud"] + day["snow"] + 0.5 * day["shadow"] + 4 * haze + age


def clearest(days: Sequence[Dict[str, Any]], *, newest: bool, this_year: int) -> Optional[Dict[str, Any]]:
    """The best day that is really clear, or None: a cloudy "best" is not offered as clear."""
    good = [d for d in days
            if all(d.get(k) is not None for k in ("seen", "cloud", "snow", "shadow", "haze"))
            and d["seen"] > MIN_SEEN and d["cloud"] <= MAX_CLOUD and d["shadow"] <= MAX_SHADOW]
    return min(good, key=lambda d: _score(d, newest, this_year), default=None)


def season(date: str) -> List[int]:
    """The month of a date and its two neighbours."""
    month = int(date[5:7])
    return [(month - 2) % 12 + 1, month, month % 12 + 1]


# --------------------------------------------------------------------------- #
# Earth Engine
# --------------------------------------------------------------------------- #
def _landsat(first: int, last: int, region):
    import ee

    def one(collection: str):
        return (ee.ImageCollection(collection).filterBounds(region)
                .filterDate(f"{first}-01-01", f"{last + 1}-01-01")
                .filter(ee.Filter.lt("CLOUD_COVER", 70)))

    col = one("LANDSAT/LT05/C02/T1_L2")
    if last >= 1999:
        col = col.merge(one("LANDSAT/LE07/C02/T1_L2"))

    def prepare(img):
        bands = (img.select(["SR_B1", "SR_B2", "SR_B3", "SR_B5"], ["blue", "green", "red", "swir"])
                 .multiply(0.0000275).add(-0.2))
        qa = img.select("QA_PIXEL")              # bits: 1 near cloud, 3 cloud, 4 shadow
        bands = (bands.addBands(qa.bitwiseAnd(0b01010).neq(0).rename("told_cloud"))
                 .addBands(qa.bitwiseAnd(0b10000).neq(0).rename("told_shadow")))
        return bands.copyProperties(img, ["system:time_start"]).set("craft", img.get("SPACECRAFT_ID"))

    return col.sort("CLOUD_COVER"), prepare


def _sentinel(first: int, last: int, region):
    import ee

    col = (ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED").filterBounds(region)
           .filterDate(f"{first}-01-01", f"{last + 1}-01-01")
           .filter(ee.Filter.lt("CLOUDY_PIXEL_PERCENTAGE", 70)))

    def prepare(img):
        bands = img.select(["B2", "B3", "B4", "B11"], ["blue", "green", "red", "swir"]).divide(10000)
        kind = img.select("SCL")                 # 3 shadow; 8, 9 cloud; 10 thin cirrus
        bands = (bands.addBands(kind.gte(8).And(kind.lte(10)).rename("told_cloud"))
                 .addBands(kind.eq(3).rename("told_shadow")))
        return bands.copyProperties(img, ["system:time_start"]).set("craft", "SENTINEL_2")

    return col.sort("CLOUDY_PIXEL_PERCENTAGE"), prepare


_SOURCES = {"landsat": _landsat, "sentinel": _sentinel}


def _with_day(img):
    import ee
    return ee.Image(img).set("day", ee.Date(img.get("system:time_start")).format("YYYY-MM-dd"))


def _days(family: str, first: int, last: int, region, area_m2: float,
          months: Optional[Sequence[int]] = None) -> List[Dict[str, Any]]:
    """Every candidate day with its cover of cloud, snow and shadow inside the area."""
    import ee

    col, prepare = _SOURCES[family](first, last, region)
    if months:
        col = col.filter(ee.Filter.Or(*[ee.Filter.calendarRange(m, m, "month") for m in months]))
    col = ee.ImageCollection(col.limit(MAX_SCENES).map(lambda i: _with_day(prepare(i))))
    scale = max(SCALE_M, math.sqrt(area_m2 / MAX_PIXELS_PER_DAY))

    def measure(img, day, craft):
        img = ee.Image(img)
        b, g, r, s = (img.select(n) for n in ("blue", "green", "red", "swir"))
        nd = g.subtract(s).divide(g.add(s))
        cloud = b.gt(0.22).And(nd.lt(0.35)).And(s.gt(0.18)).And(b.gt(r.multiply(0.85))).Or(img.select("told_cloud"))
        parts = (cloud.rename("cloud").addBands(nd.gt(0.4).And(g.gt(0.2)).rename("snow"))
                 .addBands(g.lt(0.03).Or(img.select("told_shadow")).rename("shadow"))
                 .addBands(b.mask().unmask(0).rename("seen")))
        args = dict(geometry=region, scale=scale, maxPixels=1e8, tileScale=EE_TILE_SCALE)
        stats = parts.reduceRegion(ee.Reducer.mean(), **args)
        haze = b.rename("haze").reduceRegion(ee.Reducer.percentile([25]).setOutputs(["haze"]), **args)
        return ee.Feature(None, stats.combine(haze)).set({"date": day, "craft": craft})

    def read(features) -> List[Dict[str, Any]]:
        return [f["properties"] for f in ee.FeatureCollection(features).getInfo()["features"]]

    days = read(col.map(lambda i: measure(i, i.get("day"), i.get("craft"))))
    if days and not any((d.get("seen") or 0) > MIN_SEEN for d in days):
        # The area straddles the tiles: put together those of one day. Dearer, so only a few days.
        def joined(day):
            same = col.filter(ee.Filter.eq("day", day))
            return measure(same.mosaic(), day, same.first().get("craft"))

        few = list(dict.fromkeys(d["date"] for d in days))[:MAX_JOINED_DAYS]
        days = read(ee.List(few).map(joined))
    return days


def _scene(day: Dict[str, Any], family: str) -> Scene:
    craft = str(day.get("craft") or "")
    return Scene(date=day["date"], family=family, snow=float(day["snow"]),
                 satellite="Sentinel-2" if family == "sentinel" else craft.replace("LANDSAT_", "Landsat "))


_found: Dict[str, Tuple[dt.date, Dict[str, Any]]] = {}
_lock = threading.Lock()
_FOUND_MAX = 200


def find(area: Dict[str, Any]) -> Dict[str, Any]:
    """``{"old": {...} | None, "new": {...} | None, "same_season": bool}``. Blocking; remembered for
    the day, because tomorrow may bring a newer image."""
    from .zones import area_ha

    today, key = dt.date.today(), area_key(area)
    with _lock:
        if key in _found and _found[key][0] == today:
            return _found[key][1]

    get_ee()
    import ee

    region, size = ee.Geometry(area), area_ha(area) * 10_000
    old = new = None
    for first, last in OLD_SPANS:
        old = clearest(_days("landsat", first, last, region, size), newest=False, this_year=today.year)
        if old:
            break
    recent = (today.year - 2, today.year)
    if old:
        new = clearest(_days("sentinel", *recent, region, size, season(old["date"])),
                       newest=True, this_year=today.year)
    same_season = bool(old and new)
    if not new:
        new = clearest(_days("sentinel", *recent, region, size), newest=True, this_year=today.year)
    out = {"old": _scene(old, "landsat").to_dict() if old else None,
           "new": _scene(new, "sentinel").to_dict() if new else None, "same_season": same_season}
    with _lock:
        if len(_found) >= _FOUND_MAX:
            _found.pop(next(iter(_found)))
        _found[key] = (today, out)
    return out


def latest(area: Dict[str, Any], family: str = "sentinel", until: str = "") -> Optional[Dict[str, Any]]:
    """The clearest recent day of one satellite; with ``until`` (ISO), of the year or so before that date."""
    from .zones import area_ha

    get_ee()
    import ee

    last = int(until[:4]) if until else dt.date.today().year
    days = _days(family, last - (1 if until else 2), last, ee.Geometry(area), area_ha(area) * 10_000)
    best = clearest([d for d in days if not until or d["date"] <= until], newest=True, this_year=last)
    return _scene(best, family).to_dict() if best else None


def scene_spec(scene: Dict[str, Any], area: Dict[str, Any], *, z_index: int = 5) -> Optional[Dict[str, Any]]:
    """The map layer of one scene: that day's pass over the area, in natural colour."""
    cache_key = f"clear:{scene['family']}:{scene['date']}:{area_key(area)}"
    high = 0.95 if scene["snow"] >= 0.25 else 0.62 if scene["snow"] >= 0.06 else 0.42

    def build():
        import ee
        year = int(scene["date"][:4])
        col, prepare = _SOURCES[scene["family"]](year, year, ee.Geometry(area))
        day = ee.Date(scene["date"])
        return ee.ImageCollection(col.filterDate(day, day.advance(1, "day")).map(prepare)).mosaic()

    url = get_tile_url(cache_key, build, {"bands": ["red", "green", "blue"], "min": 0, "max": high,
                                          "gamma": 1.4})
    if url is None:
        return None
    return {"id": cache_key, "url": url, "opacity": 1.0, "z_index": z_index,
            "attribution": f"{scene['satellite']}, {scene['date']} — {ATTRIBUTION[scene['family']]}",
            "max_native_zoom": 14 if scene["family"] == "sentinel" else 13}
