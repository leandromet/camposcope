"""Ground heat by day and by night, 1 km: the property against its surroundings, year by year.

``MODIS/061/MYD11A2``, the Aqua satellite, which passes at about 1:30 p.m. and 1:30 a.m.: means of
eight days under clear sky. It is the temperature of the SURFACE, not of the air: bare soil under
the sun can be tens of degrees warmer than the air above it.

What the catalogue says and this module applies: LST bands in kelvin x 50 (scale 0.02); QC bits 0-1
"mandatory" (0 good, 1 look at the rest, 2 and 3 not produced) and bits 6-7 the error of the
estimate (0: up to 1 K, 1: up to 2 K). Kept: mandatory 0 or 1 with an error up to 2 K.

The cell is about 1 km, so a cell on the boundary mixes both sides. The property's cells are those
whose centre is at least half a cell inside it, and the surroundings' at least half a cell outside.
A property without one such cell is too small, and gets no number of its own.
"""

from __future__ import annotations

import datetime as dt
import logging
from typing import Any, Dict, List, Optional, Sequence, Tuple

from ..config.settings import EE_TILE_SCALE
from .ee_client import get_ee
from .provenance import Provenance

logger = logging.getLogger(__name__)

ASSET = "MODIS/061/MYD11A2"
BANDS = {"day": ("LST_Day_1km", "QC_Day"), "night": ("LST_Night_1km", "QC_Night")}
FIRST_YEAR = 2003                       # the collection starts in July 2002
CELL_M = 927                            # the sinusoidal grid's real cell
HALF_CELL_M = CELL_M / 2
#: Of the 46 periods of a year, how many a cell must have; fewer, and the year says which season
#: was cloudy rather than how warm the ground was.
MIN_PERIODS = 23
ATTRIBUTION = "MODIS Aqua MYD11A2 v6.1, NASA LP DAAC"


def last_full_year(today: Optional[dt.date] = None) -> int:
    """The last year whose periods are all out; the product takes a few weeks."""
    today = today or dt.date.today()
    return today.year - (1 if today.month > 1 else 2)


def areas(zones_geojson: Dict[str, Any]) -> Tuple[Optional[Dict[str, Any]], Optional[Dict[str, Any]]]:
    """``(inside, around)``: where a cell's centre counts for the property, and for its rings.
    ``inside`` is None for a property too small for one cell."""
    from shapely.geometry import mapping, shape
    from shapely.ops import transform, unary_union

    from .zones import WGS84, _transformer, _utm_crs_for

    features = (zones_geojson or {}).get("features") or []
    if len(features) < 2:
        return None, None
    shapes = [shape(f["geometry"]).buffer(0) for f in features]
    middle = shapes[0].centroid
    utm = _utm_crs_for(middle.x, middle.y)
    out, back = _transformer(WGS84, utm).transform, _transformer(utm, WGS84).transform
    home = transform(out, shapes[0])
    everything = transform(out, unary_union(shapes)).buffer(1).buffer(-1)
    inside = home.buffer(-HALF_CELL_M)
    around = everything.difference(home.buffer(HALF_CELL_M))
    return tuple(None if g.is_empty else mapping(transform(back, g).simplify(0.0001))
                 for g in (inside, around))


def ground_heat(zones_geojson: Dict[str, Any]) -> Tuple[List[Dict[str, Any]], Provenance]:
    """Rows of ``zone`` ("property" | "around"), ``year``, ``day``, ``night`` in degrees Celsius,
    None where cloud left too few periods. One request."""
    inside, around = areas(zones_geojson)
    wanted = {k: g for k, g in (("property", inside), ("around", around)) if g}
    if not wanted:
        raise ValueError("no area to read")
    get_ee()
    import ee

    years = list(range(FIRST_YEAR, last_full_year() + 1))
    zones = ee.FeatureCollection([ee.Feature(ee.Geometry(g), {"zone": k}) for k, g in wanted.items()])
    col = ee.ImageCollection(ASSET)
    grid = col.first().select(BANDS["day"][0]).projection()

    def clean(img):
        parts = []
        for name, (band, quality) in BANDS.items():
            qc = img.select(quality)
            good = qc.bitwiseAnd(0b11).lte(1).And(qc.rightShift(6).bitwiseAnd(0b11).lte(1))
            parts.append(img.select(band).updateMask(good).multiply(0.02).subtract(273.15).rename(name))
        return ee.Image.cat(parts)

    def one_year(year):
        periods = col.filterDate(f"{year}-01-01", f"{year + 1}-01-01").map(clean)
        return (periods.mean().updateMask(periods.count().gte(MIN_PERIODS))
                .rename([f"{part}_{year}" for part in BANDS]))

    # Unweighted: a cell counts by its centre, which is what `areas` was drawn for.
    listed = ee.Image.cat([one_year(y) for y in years]).reduceRegions(
        collection=zones, reducer=ee.Reducer.mean().unweighted(), crs=grid,
        scale=grid.nominalScale(), tileScale=EE_TILE_SCALE).getInfo()
    rows = [{"zone": f["properties"]["zone"], "year": y,
             **{part: f["properties"].get(f"{part}_{y}") for part in BANDS}}
            for f in listed["features"] for y in years]
    rows = [r for r in rows if r["day"] is not None or r["night"] is not None]
    prov = Provenance(
        name="ground_heat", dataset_id=ASSET, bands=[b for pair in BANDS.values() for b in pair],
        scale_m=CELL_M, reducer="mean (unweighted) of yearly means of 8-day periods",
        tile_scale=EE_TILE_SCALE, geometry=around,
        extra={"years": years, "quality": "mandatory QA 0-1 and LST error <= 2 K",
               "min_periods": MIN_PERIODS, "property_large_enough": bool(inside),
               "attribution": ATTRIBUTION})
    return rows, prov


# --------------------------------------------------------------------------- #
# What the result says (plain Python; quantities only, constraint C4)
# --------------------------------------------------------------------------- #
def paired(rows: Sequence[Dict[str, Any]], part: str) -> List[Tuple[int, float, float]]:
    """``(year, property, around)`` for the years both have."""
    by = {(r["zone"], r["year"]): r[part] for r in rows if r.get(part) is not None}
    return [(y, by["property", y], by["around", y])
            for y in sorted({y for z, y in by if z == "property"}) if ("around", y) in by]


def difference(rows: Sequence[Dict[str, Any]], part: str) -> Optional[Tuple[float, int, int]]:
    """The mean difference in degrees, with the first and last year it covers."""
    pairs = paired(rows, part)
    if not pairs:
        return None
    return round(sum(p - a for _, p, a in pairs) / len(pairs), 1), pairs[0][0], pairs[-1][0]


_T = {
    "pt": {"warmer": "Mais quente que o entorno", "cooler": "Mais frio que o entorno",
           "equal": "Igual ao entorno", "day": "Dia, por volta de 13h30", "night": "Noite, por volta de 1h30",
           "span": "Média de {a} a {b}"},
    "en": {"warmer": "Warmer than its surroundings", "cooler": "Cooler than its surroundings",
           "equal": "Same as its surroundings", "day": "Day, about 1:30 p.m.",
           "night": "Night, about 1:30 a.m.", "span": "Mean of {a} to {b}"},
}


def headline(rows: Sequence[Dict[str, Any]], lang: str) -> List[Dict[str, str]]:
    """The difference by day and by night, as a number and what it means."""
    from ..report_kit.text import fmt_signed

    t, out = _T[lang if lang in _T else "pt"], []
    for part in BANDS:
        found = difference(rows, part)
        if found:
            d, a, b = found
            out.append({"part": t[part], "number": f"{fmt_signed(d, 1, lang)} °C",
                        "text": t["warmer" if d > 0 else "cooler" if d < 0 else "equal"],
                        "span": t["span"].format(a=a, b=b)})
    return out


def table(rows: Sequence[Dict[str, Any]], lang: str) -> List[Dict[str, str]]:
    """One line per year; a dash where there is no value."""
    from ..report_kit.text import fmt_num

    by = {(r["zone"], r["year"]): r for r in rows}
    return [{"year": str(y), **{f"{part}_{zone}": fmt_num(by.get((zone, y), {}).get(part), 1, lang)
                                for part in BANDS for zone in ("property", "around")}}
            for y in sorted({r["year"] for r in rows}, reverse=True)]
