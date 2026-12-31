"""The "Recuperar" page: the property in squares of 1 ha, or larger when it is too big (doc/15-recuperar-pra-cra.md).

Each square holds the share of native vegetation MapBiomas sees, the slope and whether a river
strip crosses it. From that come the hectares above or below the usual legal-reserve percentage
of the place, and a suggested order of recovery.

The Forest Code looks at two dates: 22 July 2008 and today. So does this page, with MapBiomas 2008 (one map
for the whole year) and the latest one: what was already missing in 2008 is kept apart from what was cleared
after it (``reference``), and river strips already in use in 2008 are narrower (``old_strip``).

Scenarios, never a verdict (decision D9): nothing here says what the law requires of a property.
One Earth Engine call brings the squares; everything after it is plain numpy and shapely.
"""

from __future__ import annotations

import base64
import heapq
import io
import logging
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple

import numpy as np
import requests
import shapely
from pyproj import CRS, Transformer
from shapely.geometry import shape
from shapely.ops import transform, unary_union

from ..config import datasets as ds
from ..config import ibge_vegetation as iv
from ..config import mapbiomas as mb
from .ee_client import get_ee
from . import springs
from .zones import WGS84, area_ha

logger = logging.getLogger(__name__)

CELL_M = 100
#: Side of the squares, in metres: 1 ha, then 2.25, 4 and 25 ha for larger areas.
SIZES = (CELL_M, 150, 200, 500)
#: Squares around the property that are also read, to see what it can connect to.
AROUND_M = 2000
#: Earth Engine reads a point every 25 m in any size of square: at 83 m a third of the 25 to 45 degree
#: slopes disappeared. Large areas are read in bands of up to this many points, a few at a time.
FINE_M, MAX_READ, READERS = 25, 4_800_000, 4
#: Above this the next size is used. With more, 1 ha squares took 10 to 23 s against 4 to 6 s for
#: 2.25 ha ones (eight properties, 31 December 2026), and were too small to tell apart on the map.
GOOD_SQUARES = 100_000
#: Above this it is too much for one property. Only the last size goes this far.
MAX_SQUARES = 300_000
YEAR = mb.MAPBIOMAS_YEAR_END
YEAR_LAW = 2008

#: MapBiomas classes that are native vegetation, standing or grown back. Water, rock and dunes are
#: natural but are not vegetation, and planted forest is not native.
NATIVE = (1, 3, 4, 5, 6, 10, 11, 12, 13, 32, 49, 50)

#: A river's protected strip is at least this wide on each side (Law 12.651/2012, art. 4, I, a).
STRIP_M = 30
#: And a spring's protected circle has at least this radius (art. 4, IV).
SPRING_M = 50
#: A patch smaller than this many hectares is not worth joining to.
MIN_PATCH_HA = 5
#: The longest gap between two patches that is still suggested as a connection.
MAX_LINK_M = 1000

RIVERS_URL = "https://geoservicos.ibge.gov.br/geoserver/wfs"
#: IBGE's finest published rivers in each state: (layer, scale). Elsewhere 1:250,000.
RIVERS = {
    "RJ": ("BC25_RJ_2018_EDGV_3.0", 25), "SC": ("bc25_sc_2020", 25),
    "AC": ("BC100_AC_2023", 100), "AL": ("BC100_AL_2022", 100), "ES": ("BC100_ES", 100),
    "GO": ("BC100_GO_DF_2022", 100), "DF": ("BC100_GO_DF_2022", 100), "RS": ("BC100_RS_2021", 100),
    "SE": ("BC100_SE_2019", 100),
}
RIVERS_COUNTRY = ("BC250_2023", 250)
MAX_RIVERS = 8000
#: Springs sent to the map, spread over the property when there are more; the count is always of all.
MAX_POINTS = 4000

NATIVE_SQ, RIVER, RECENT, LINK, EDGE, USE = "native", "river", "recent", "link", "edge", "use"
KINDS = (NATIVE_SQ, RIVER, RECENT, LINK, EDGE, USE)
COLORS = {NATIVE_SQ: "#1b7837", RIVER: "#2c70d9", RECENT: "#8a1c5c", LINK: "#e0731d", EDGE: "#f3c969", USE: "#efe9dc"}


class TooLarge(ValueError):
    """More squares than one request can bring."""


# --------------------------------------------------------------------------- #
# The usual percentage of the place
# --------------------------------------------------------------------------- #
def in_legal_amazon(uf: str, lat: float, lon: float) -> bool:
    """Law 12.651/2012, art. 3, I, which gives the limit in states and coordinates."""
    uf = (uf or "").upper()
    if uf in ("AC", "PA", "AM", "RR", "RO", "AP", "MT"):
        return True
    if uf in ("TO", "GO"):
        return lat > -13.0
    return uf == "MA" and lon < -44.0


def vegetation_kind(legend: str, contact: str = "") -> str:
    """IBGE's vegetation name -> forest, cerrado, grassland, mixed or other, for art. 12."""
    text = (contact or legend or "").lower()
    if text.startswith("contato"):
        sides = text.removeprefix("contato ").split("/")
        return "forest" if all(side.startswith("floresta") for side in sides) else "mixed"
    if text.startswith("floresta"):
        return "forest"
    if text.startswith("savana") and "estépica" not in text:
        return "cerrado"
    return "grassland" if text.startswith("estepe") else "other"


#: Art. 12, I. Mixed and other vegetation follows the biome (``usual_reserve``).
_AMAZON_PCT = {"forest": 80, "cerrado": 35, "grassland": 20}


def usual_reserve(amazon: bool, shares: Mapping[str, float], biome: str = "") -> Dict[str, Any]:
    """The usual percentage: 20 outside the Legal Amazon; inside, by the vegetation of each part
    (art. 12, I and § 2). Where the vegetation is a transition the biome decides: cerrado 35, else 80.
    ``unusual`` are the other percentages that can apply in some cases."""
    if not amazon:
        return {"pct": 20.0, "unusual": [], "sure": True, "amazon": False}
    total = sum(shares.values()) or 1.0
    shares = {k: v / total for k, v in shares.items() if v / total >= 0.01} or {"other": 1.0}
    size = sum(shares.values())
    by_biome = 35 if biome == "Cerrado" else 80
    used = {k: _AMAZON_PCT.get(k, by_biome) for k in shares}
    pct = sum(used[k] * v for k, v in shares.items()) / size
    unusual = []
    if 80 in used.values():
        unusual.append(50)                     # §§ 4 and 5: some municipalities and states
    if set(shares) & {"mixed", "other"}:
        unusual.append(80 if by_biome == 35 else 35)
    return {"pct": round(pct, 1), "unusual": unusual, "amazon": True,
            "sure": not set(shares) & {"mixed", "other"}}


# --------------------------------------------------------------------------- #
# The squares
# --------------------------------------------------------------------------- #
@dataclass
class Grid:
    """Squares of ``cell`` metres on the SIRGAS 2000 UTM zone of the property; arrays are [row, column]."""

    x0: float
    y1: float
    crs: CRS
    geom: Any                       # the property, in ``crs``
    inside: np.ndarray              # share of the square inside the property
    native: np.ndarray              # share of native vegetation, YEAR
    native_2008: np.ndarray
    lost: np.ndarray                # native in 2008 and not in YEAR
    steep: np.ndarray               # share steeper than 45 degrees
    sloping: np.ndarray             # share between 25 and 45 degrees
    strip: np.ndarray               # share covered by river strips and spring circles, in the property
    strip_old: np.ndarray           # the same with the widths of art. 61-A, for land in use in 2008
    cell: int = CELL_M

    @property
    def river(self) -> np.ndarray:
        """The strip crosses the square, and not only by a corner."""
        return self.strip >= 0.05

    @property
    def mine(self) -> np.ndarray:
        """The squares that count as the property's: half or more inside."""
        return self.inside >= 0.5


def sirgas_utm(lon: float, lat: float) -> CRS:
    zone = int((lon + 180) // 6) + 1
    return CRS.from_proj4(f"+proj=utm +zone={zone} {'+south ' if lat < 0 else ''}+ellps=GRS80 +units=m +no_defs")


def frame(geom) -> Tuple[float, float, int, int, int]:
    """Left, top, columns, rows and side of the squares: the smallest of ``SIZES`` that suits."""
    a, b, c, d = geom.bounds
    for cell in SIZES:
        x0 = (a - AROUND_M) // cell * cell
        y1 = -((-(d + AROUND_M)) // cell) * cell
        cols = int(-((x0 - c - AROUND_M) // cell))
        rows = int(-((b - AROUND_M - y1) // cell))
        if cols * rows <= (MAX_SQUARES if cell == SIZES[-1] else GOOD_SQUARES):
            return x0, y1, cols, rows, cell
    raise TooLarge(f"{cols * rows} squares of {cell} m")


def share_covered(geom, x0: float, y1: float, cols: int, rows: int, cell: int) -> np.ndarray:
    """How much of each square a geometry covers, by exact area.

    For the larger squares, where the points of ``share_inside`` would be too far apart to see a river's
    strip. Cuts the geometry in four again and again, so each square only meets the piece near it.
    """
    out = np.zeros((rows, cols), dtype="float32")
    side = 1
    while side < max(rows, cols):
        side *= 2
    todo = [(geom, 0, 0, side)]
    while todo:
        piece, i, j, n = todo.pop()
        if i >= rows or j >= cols:
            continue
        x, y, width = x0 + j * cell, y1 - i * cell, n * cell
        piece = shapely.intersection(piece, shapely.box(x, y - width, x + width, y))
        share = piece.area / width ** 2
        if share == 0:
            continue
        if n == 1 or share > 1 - 1e-9:
            out[i:i + n, j:j + n] = min(share, 1.0)
            continue
        half = n // 2
        todo += [(piece, i, j, half), (piece, i, j + half, half),
                 (piece, i + half, j, half), (piece, i + half, j + half, half)]
    return out


def share_inside(geom, x0: float, y1: float, cols: int, rows: int, parts: int = 10) -> np.ndarray:
    """How much of each square a geometry covers, from ``parts`` x ``parts`` points."""
    step = CELL_M / parts
    out = np.zeros((rows, cols), dtype="float32")
    if geom.is_empty:
        return out
    a, b, c, d = geom.bounds                   # only the squares the geometry can touch
    j0, j1 = max(0, int((a - x0) // CELL_M)), min(cols, int((c - x0) // CELL_M) + 1)
    i0, i1 = max(0, int((y1 - d) // CELL_M)), min(rows, int((y1 - b) // CELL_M) + 1)
    if j1 <= j0 or i1 <= i0:
        return out
    xs = x0 + j0 * CELL_M + step * (np.arange((j1 - j0) * parts) + 0.5)
    ys = y1 - i0 * CELL_M - step * (np.arange((i1 - i0) * parts) + 0.5)
    shapely.prepare(geom)
    for i in range(i1 - i0):                   # a row at a time keeps the memory small
        xx, yy = np.meshgrid(xs, ys[i * parts:(i + 1) * parts])
        hit = shapely.contains_xy(geom, xx, yy)
        out[i0 + i, j0:j1] = hit.reshape(parts, j1 - j0, parts).mean((0, 2))
    return out


def _fetch_shares(x0: float, y1: float, cols: int, rows: int, epsg: str, cell: int = CELL_M) -> Dict[str, np.ndarray]:
    import ee

    n = cell // FINE_M
    cover = ee.Image(mb.MAPBIOMAS_COLLECTIONS[mb.MAPBIOMAS_DEFAULT_COLLECTION])

    def native(year: int):
        return cover.select(mb.band_for_year(year)).remap(list(NATIVE), [1] * len(NATIVE), 0).unmask(0)

    surface = ee.ImageCollection("COPERNICUS/DEM/GLO30").select("DEM")
    surface = surface.mosaic().setDefaultProjection(surface.first().projection())
    slope = ee.Terrain.slope(surface).unmask(0)
    now, then = native(YEAR), native(YEAR_LAW)
    image = ee.Image.cat(
        now.rename("native"), then.rename("native_2008"), then.And(now.Not()).rename("lost"),
        slope.gt(45).rename("steep"), slope.gt(25).And(slope.lte(45)).rename("sloping"),
    ).toByte()

    def band(first: int, count: int) -> Dict[str, np.ndarray]:
        fine = ee.data.computePixels({
            "expression": image, "fileFormat": "NUMPY_NDARRAY",
            "grid": {"dimensions": {"width": cols * n, "height": count * n}, "crsCode": epsg,
                     "affineTransform": {"scaleX": FINE_M, "shearX": 0, "translateX": x0,
                                         "shearY": 0, "scaleY": -FINE_M, "translateY": y1 - first * cell}},
        })
        return {k: fine[k].reshape(count, n, cols, n).mean((1, 3)).astype("float32") for k in fine.dtype.names}

    each = max(1, MAX_READ // (cols * n * n))
    starts = range(0, rows, each)
    with ThreadPoolExecutor(READERS) as pool:   # its own: this already runs in the Earth Engine one
        parts = list(pool.map(lambda first: band(first, min(each, rows - first)), starts))
    return {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}


def _fetch_rivers(bounds: Sequence[float], uf: str) -> Tuple[List[Any], int]:
    """River lines inside ``bounds`` (degrees) and their scale in thousands."""
    for layer, scale in dict.fromkeys((RIVERS.get(uf, RIVERS_COUNTRY), RIVERS_COUNTRY)):
        try:
            lines = _river_layer(layer, bounds)
        except (requests.RequestException, ValueError) as exc:
            if scale == RIVERS_COUNTRY[1]:
                raise
            logger.warning("%s did not load, using the country's: %s", layer, exc)
            continue
        # None at the finer scale may also mean a gap in that map, and a full answer may be cut short.
        if scale == RIVERS_COUNTRY[1] and len(lines) >= MAX_RIVERS:
            return _rivers_in_quarters(layer, bounds), scale
        if scale == RIVERS_COUNTRY[1] or 0 < len(lines) < MAX_RIVERS:
            return lines, scale
    return [], RIVERS_COUNTRY[1]


def _rivers_in_quarters(layer: str, bounds: Sequence[float], deep: int = 3) -> List[Any]:
    """The rivers of an area with more of them than one answer brings, each only once."""
    west, south, east, north = bounds
    x, y = (west + east) / 2, (south + north) / 2
    found: Dict[bytes, Any] = {}
    for part in ((west, south, x, y), (x, south, east, y), (west, y, x, north), (x, y, east, north)):
        lines = _river_layer(layer, part)
        if len(lines) >= MAX_RIVERS:
            if not deep:
                raise ValueError("too many rivers for this area")
            lines = _rivers_in_quarters(layer, part, deep - 1)
        found.update((line.wkb, line) for line in lines)
    return list(found.values())


def _river_layer(layer: str, bounds: Sequence[float]) -> List[Any]:
    r = requests.get(RIVERS_URL, timeout=(6, 20), params={
        "service": "WFS", "version": "1.0.0", "request": "GetFeature", "typeName": f"CCAR:{layer}_Trecho_Drenagem_L",
        "bbox": ",".join(f"{v:.5f}" for v in bounds), "outputFormat": "application/json", "maxFeatures": MAX_RIVERS})
    r.raise_for_status()
    return [shape(f["geometry"]) for f in r.json().get("features") or [] if f.get("geometry")]


def _fetch_biome(lat: float, lon: float) -> str:
    import ee

    names = ee.FeatureCollection(ds.IBGE_BIOME_DOMAIN["asset"]).filterBounds(ee.Geometry.Point([lon, lat]))
    return (names.aggregate_array("nm_bm").getInfo() or [""])[0]


def _fetch_vegetation(geojson: Mapping[str, Any]) -> Dict[str, float]:
    """Hectares of each vegetation kind in the property, from IBGE's map of what grew there."""
    import ee

    here = ee.Geometry(dict(geojson))
    parts = ee.FeatureCollection(iv.IBGE_VEG_ASSET).filterBounds(here).map(
        lambda f: ee.Feature(None, {"legend": f.get("legenda_1"), "contact": f.get("nm_contat"),
                                    "ha": f.geometry().intersection(here, 10).area(10).divide(10000)}))
    out: Dict[str, float] = {}
    for f in parts.getInfo()["features"]:
        p = f["properties"]
        if (p.get("legend") or "").startswith("Corpo d"):
            continue                           # water has no vegetation type
        kind = vegetation_kind(p.get("legend") or "", p.get("contact") or "")
        out[kind] = out.get(kind, 0.0) + float(p["ha"])
    return out


# --------------------------------------------------------------------------- #
# The suggested order
# --------------------------------------------------------------------------- #
def patches(native: np.ndarray) -> np.ndarray:
    """Number of the patch each square belongs to; squares touching by a corner are together."""
    rows, cols = native.shape
    label = np.zeros(native.shape, dtype=int)
    count = 0
    for start in zip(*np.where(native)):
        if label[start]:
            continue
        count += 1
        label[start], stack = count, [start]
        while stack:
            i, j = stack.pop()
            for a in range(max(0, i - 1), min(rows, i + 2)):
                for b in range(max(0, j - 1), min(cols, j + 2)):
                    if native[a, b] and not label[a, b]:
                        label[a, b] = count
                        stack.append((a, b))
    return label


def links(native: np.ndarray, mine: np.ndarray, river: np.ndarray, cell: int = CELL_M) -> np.ndarray:
    """Squares of the property that join separate patches by the shortest ways.

    Every patch grows at once through the property; where two meet is the best way between them.
    The cheapest meetings are kept until nothing else joins (a minimum spanning tree). River squares
    cost half, because they would be recovered anyway.
    """
    label = patches(native)
    longest = MAX_LINK_M / cell                # in squares
    size = np.bincount(label.ravel())
    keep = np.flatnonzero(size * cell ** 2 >= MIN_PATCH_HA * 10_000)
    keep = keep[keep > 0]
    out = np.zeros_like(mine)
    if len(keep) < 2:
        return out
    owner = np.where(np.isin(label, keep), label, 0)
    cost = np.where(owner > 0, 0.0, np.inf)
    came: Dict[Tuple[int, int], Tuple[int, int]] = {}
    # Only squares beside the property can start: growth never crosses the neighbours' land.
    heap = [(0.0, int(i), int(j)) for i, j in zip(*np.where(owner > 0))]
    heapq.heapify(heap)
    rows, cols = native.shape
    meet: Dict[Tuple[int, int], Tuple[float, Any, Any]] = {}
    while heap:
        c, i, j = heapq.heappop(heap)
        if c > cost[i, j]:
            continue
        for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
            if not (0 <= a < rows and 0 <= b < cols):
                continue
            if owner[a, b] and owner[a, b] != owner[i, j]:
                pair = tuple(sorted((int(owner[i, j]), int(owner[a, b]))))
                total = c + cost[a, b]
                if total <= longest and (pair not in meet or total < meet[pair][0]):
                    meet[pair] = (total, (i, j), (a, b))
            if owner[a, b] or not mine[a, b]:
                continue
            step = c + (0.5 if river[a, b] else 1.0)
            if step < cost[a, b] and step <= longest:
                cost[a, b], owner[a, b], came[(a, b)] = step, owner[i, j], (i, j)
                heapq.heappush(heap, (step, a, b))
    root = {int(k): int(k) for k in keep}

    def find(k: int) -> int:
        while root[k] != k:
            k = root[k]
        return k

    for (p, q), (_total, one, other) in sorted(meet.items(), key=lambda m: m[1][0]):
        if find(p) == find(q):
            continue
        root[find(p)] = find(q)
        for square in (one, other):
            while square in came:
                out[square] = True
                square = came[square]
    return out & mine & ~native


def classify(grid: Grid) -> np.ndarray:
    """The kind of each square of the property (index in KINDS), -1 outside it."""
    mine, native = grid.mine, grid.native >= 0.5
    out = np.full(mine.shape, -1, dtype=int)
    out[mine] = KINDS.index(USE)
    around = np.zeros(mine.shape, dtype=int)
    padded = np.pad(native, 1)
    for a in (0, 1, 2):
        for b in (0, 1, 2):
            if (a, b) != (1, 1):
                around += padded[a:a + mine.shape[0], b:b + mine.shape[1]]
    out[mine & (around >= 3)] = KINDS.index(EDGE)
    out[links(native, mine, grid.river, grid.cell)] = KINDS.index(LINK)
    out[mine & (grid.native_2008 >= 0.5)] = KINDS.index(RECENT)      # and not native now, see below
    out[mine & grid.river] = KINDS.index(RIVER)
    out[mine & native] = KINDS.index(NATIVE_SQ)
    return out


def summary(grid: Grid, kinds: np.ndarray, total_ha: float) -> Dict[str, Any]:
    """Hectares, by area and not by counting squares, scaled to the property's own area."""
    measured = float(grid.inside.sum()) or 1.0
    k = total_ha / measured
    rows = []
    for index, kind in enumerate(KINDS):
        at = kinds == index
        share = grid.native if kind == NATIVE_SQ else 1 - grid.native
        rows.append({"kind": kind, "color": COLORS[kind], "squares": int(at.sum()),
                     "ha": round(float((grid.inside * share)[at].sum()) * k, 1)})

    def of(layer: np.ndarray) -> float:
        return round(float((grid.inside * layer).sum()) * k, 1)

    return {"total_ha": round(total_ha, 1), "native_ha": of(grid.native), "native_2008_ha": of(grid.native_2008),
            "lost_ha": of(grid.lost), "steep_ha": of(grid.steep), "sloping_ha": of(grid.sloping),
            "strip_ha": round(float(grid.strip.sum()) * k, 1),
            "strip_open_ha": round(float((grid.strip * (1 - grid.native)).sum()) * k, 1),
            "strip_lost_ha": round(float((grid.strip * grid.lost).sum()) * k, 1),
            "strip_old_ha": round(float((grid.strip_old * np.clip(1 - grid.native - grid.lost, 0, 1)).sum()) * k, 1),
            "rows": rows}


#: A property of up to this many fiscal modules keeps the vegetation it had in 2008 (art. 67).
SMALL_MODULES = 4


def old_strip(modules: float) -> Tuple[int, int]:
    """Metres to recover beside rivers and around springs where the land was in use in 2008 (art. 61-A,
    §§ 1 to 5). Above 4 modules the state sets 20 to 100 m for rivers; the least is used."""
    for limit, metres in ((1, 5), (2, 8), (4, 15)):
        if 0 < modules <= limit:
            return metres, 15
    return 20, 15


def reference(total_ha: float, native_ha: float, native_2008_ha: float, pct: float, modules: float = 0) -> Dict[str, Any]:
    """How much native vegetation the property is compared with, and since when some is missing.

    The usual percentage (art. 12); up to 4 fiscal modules, with less than it in 2008, the vegetation of
    2008 (art. 67). ``missing_2008`` was already missing then (art. 66); ``missing_after`` came later (art. 17).
    """
    usual = total_ha * pct / 100.0
    small = 0 < modules <= SMALL_MODULES and native_2008_ha < usual
    target = native_2008_ha if small else usual
    missing = max(0.0, target - native_ha)
    before = min(missing, max(0.0, target - native_2008_ha))
    return {"small": small, "target_ha": round(target, 1), "missing_ha": round(missing, 1),
            "missing_2008": round(before, 1), "missing_after": round(missing - before, 1),
            "then_missing": round(max(0.0, target - native_2008_ha), 1)}


def against(total_ha: float, native_ha: float, pct: float) -> Dict[str, Any]:
    """What the percentage means in hectares here, and how far the native vegetation is from it."""
    target = total_ha * pct / 100.0
    return {"pct": pct, "target_ha": round(target, 1), "gap_ha": round(native_ha - target, 1),
            "above": native_ha >= target}


#: Art. 66, § 2: up to 20 years, at least a tenth of the area every two years.
STEP_YEARS, LAW_STEPS, PLAN_STEPS = 2, 10, 5


def plan(rows: Sequence[Mapping[str, Any]], missing_2008: float, missing_after: float,
         strips: float = 0) -> List[Dict[str, Any]]:
    """Ten years in five steps, filled in the suggested order.

    What was missing in 2008 goes at the law's own rhythm, a tenth every two years, so ten years is half.
    What was cleared after it is all in the ten years: the law asks to start soon (art. 17, § 4).
    ``strips``, the riverside and spring hectares to recover, always fit in the ten years; they count as
    reserve too (art. 15). With nothing missing, the squares by rivers and between patches are shared out.
    """
    left = {r["kind"]: float(r["ha"]) for r in rows if r["kind"] != NATIVE_SQ}
    order = [RIVER, RECENT, LINK, EDGE, USE]
    if missing_2008 + missing_after > 0:
        each = max(missing_2008 / LAW_STEPS + missing_after / PLAN_STEPS, strips / PLAN_STEPS)
    else:
        order = [RIVER, LINK]
        each = sum(left.get(k, 0) for k in order) / PLAN_STEPS
    out = []
    for n in range(PLAN_STEPS):
        need, parts = each, []
        for kind in order:
            take = min(need, left.get(kind, 0.0))
            if take >= 0.05:
                parts.append({"kind": kind, "ha": round(take, 1)})
                left[kind] -= take
                need -= take
        if parts:
            out.append({"from": n * STEP_YEARS + 1, "to": (n + 1) * STEP_YEARS,
                        "ha": round(each - max(need, 0), 1), "parts": parts})
    return out


# --------------------------------------------------------------------------- #
# For the map
# --------------------------------------------------------------------------- #
def spread(points: List[Any]) -> List[Any]:
    """Up to ``MAX_POINTS`` of them, taken evenly along the list, so no part of the property looks empty."""
    if len(points) <= MAX_POINTS:
        return points
    return [points[i] for i in np.linspace(0, len(points) - 1, MAX_POINTS).round().astype(int)]


def picture(grid: Grid, kinds: np.ndarray) -> Dict[str, Any]:
    """The squares as a small PNG, with its corners in degrees.

    A picture and not shapes: 6 000 ha of broken-up land is 670 kB of coordinates and 30 kB of
    picture. Each point of it is looked up in the grid, so the squares stay in their true place
    although the map uses another projection.
    """
    from PIL import Image

    a, b, c, d = grid.geom.bounds
    back = Transformer.from_crs(grid.crs, WGS84, always_xy=True)
    west, south, east, north = back.transform_bounds(a - grid.cell, b - grid.cell, c + grid.cell, d + grid.cell)
    side = max(c - a, d - b) / grid.cell + 2
    per_square = max(1, min(16, int(1800 / side)))
    web = Transformer.from_crs(CRS.from_epsg(3857), grid.crs, always_xy=True)
    to_web = Transformer.from_crs(WGS84, CRS.from_epsg(3857), always_xy=True)
    (wx, wy), (ex, ny) = to_web.transform(west, south), to_web.transform(east, north)
    scale = per_square * side / max(ex - wx, ny - wy)
    width, height = max(1, round((ex - wx) * scale)), max(1, round((ny - wy) * scale))
    xx, yy = np.meshgrid(wx + (np.arange(width) + 0.5) / scale, ny - (np.arange(height) + 0.5) / scale)
    x, y = web.transform(xx, yy)
    col, row = (x - grid.x0) / grid.cell, (grid.y1 - y) / grid.cell
    i, j = np.floor(row).astype(int), np.floor(col).astype(int)
    ok = (i >= 0) & (j >= 0) & (i < kinds.shape[0]) & (j < kinds.shape[1])
    value = np.where(ok, kinds[np.clip(i, 0, kinds.shape[0] - 1), np.clip(j, 0, kinds.shape[1] - 1)], -1)
    pixels = np.where(value >= 0, value + 1, 0).astype("uint8")
    if per_square >= 12:                       # the white line between squares; finer, it turns into stripes
        line = ((col - np.floor(col)) < 1.0 / per_square) | ((row - np.floor(row)) < 1.0 / per_square)
        pixels[(value >= 0) & line] = len(KINDS) + 1
    image = Image.fromarray(pixels, mode="P")
    palette = [0, 0, 0]
    for kind in KINDS:
        palette += [int(COLORS[kind][n:n + 2], 16) for n in (1, 3, 5)]
    image.putpalette(palette + [255, 255, 255])
    out = io.BytesIO()
    image.save(out, "PNG", transparency=0, optimize=True)
    return {"url": "data:image/png;base64," + base64.b64encode(out.getvalue()).decode(),
            "bounds": [[south, west], [north, east]]}


# --------------------------------------------------------------------------- #
# All of it
# --------------------------------------------------------------------------- #
def build(geojson: Mapping[str, Any], uf: str, modules: float = 0, municipality: str = "") -> Dict[str, Any]:
    """Everything the page shows, as plain values. ``modules`` are the fiscal modules, 0 when unknown."""
    started = time.monotonic()
    get_ee()                                   # before the parallel calls, which need it ready
    here = shape(dict(geojson))
    lon, lat = here.centroid.x, here.centroid.y
    crs = sirgas_utm(lon, lat)
    zone = int((lon + 180) // 6) + 1
    epsg = f"EPSG:{(31960 if lat < 0 else 31954) + zone}"
    forward = Transformer.from_crs(WGS84, crs, always_xy=True).transform
    geom = shapely.make_valid(transform(forward, here))
    x0, y1, cols, rows, cell = frame(geom)

    from .ee_concurrency import get_ee_executor
    pool = get_ee_executor()
    shares_job = pool.submit(_fetch_shares, x0, y1, cols, rows, epsg, cell)
    pad = AROUND_M / 100_000
    a, b, c, d = here.bounds
    rivers_job = pool.submit(_fetch_rivers, (a - pad, b - pad, c + pad, d + pad), (uf or "").upper())
    springs_job = pool.submit(springs.inside, a - 0.001, b - 0.001, c + 0.001, d + 0.001)
    amazon = in_legal_amazon(uf, lat, lon)
    biome_job = pool.submit(_fetch_biome, lat, lon)
    vegetation_job = pool.submit(_fetch_vegetation, geojson) if amazon else None

    def share(what, parts: int = 10) -> np.ndarray:
        if cell > CELL_M:
            return share_covered(what, x0, y1, cols, rows, cell)
        return share_inside(what, x0, y1, cols, rows, parts)

    inside = share(geom)
    shares = shares_job.result()
    rivers: Optional[List[Any]]
    scale = 0
    try:
        lines, scale = rivers_job.result()
        rivers = [transform(forward, r) for r in lines]
    except Exception as exc:                   # noqa: BLE001 - the page says so and goes on
        logger.warning("IBGE rivers did not load: %s", exc)
        rivers = None
    points: Optional[np.ndarray]
    try:
        points = springs_job.result()
    except Exception as exc:                   # noqa: BLE001 - same as the rivers
        logger.warning("The springs did not load: %s", exc)
        points = None
    here_springs: List[List[float]] = []
    known = springs.covers(municipality, points) if points is not None else False
    river_old, spring_old = old_strip(modules)
    # Each river on its own and then together: the whole network at once takes three times the memory.
    protect, protect_old = ([shapely.union_all(shapely.buffer(np.array(rivers), width))] if rivers else []
                            for width in (STRIP_M, river_old))
    if points is not None and len(points):
        x, y = forward(points[:, 0], points[:, 1])
        for radius, parts in ((SPRING_M, protect), (spring_old, protect_old)):
            parts.append(shapely.union_all(shapely.buffer(shapely.points(x, y), radius)))
        here_springs = points[shapely.contains_xy(geom, x, y)].round(6).tolist()
    strip, strip_old = (unary_union(p).intersection(geom) if p else shapely.Polygon() for p in (protect, protect_old))
    grid = Grid(x0=x0, y1=y1, crs=crs, geom=geom, inside=inside,
                strip=share(strip), strip_old=share(strip_old, 20), cell=cell, **shares)
    vegetation = vegetation_job.result() if vegetation_job else {}
    kinds = classify(grid)
    out = summary(grid, kinds, area_ha(dict(geojson)))
    out.update(square_ha=cell ** 2 / 10_000, reserve=usual_reserve(amazon, vegetation, biome_job.result()),
               biome=biome_job.result(), vegetation=vegetation, rivers_loaded=rivers is not None,
               rivers_scale=scale, springs_loaded=points is not None, springs_known=known,
               modules=float(modules or 0), old_river_m=river_old, old_spring_m=spring_old,
               springs=len(here_springs), spring_points=spread(here_springs), uf=(uf or "").upper(),
               river_km=round(sum(r.intersection(geom).length for r in rivers or []) / 1000, 1),
               picture=picture(grid, kinds), seconds=round(time.monotonic() - started, 1))
    logger.info("Recover: %d squares of %d m in %.1fs", cols * rows, cell, out["seconds"])
    return out


__all__ = ["Grid", "TooLarge", "against", "build", "classify", "picture", "old_strip", "plan", "reference",
           "in_legal_amazon", "links", "patches",
           "summary", "usual_reserve", "vegetation_kind", "COLORS", "KINDS", "YEAR", "YEAR_LAW"]
