"""Property polygon → the zones every analysis consumes.

The central abstraction of doc/02-architecture.md §3: a :class:`Zone` is a named
geometry with a computed area, and *every* analysis function takes a list of
them. Zone 0 is always the property; the rest are neighbourhood rings.

**Rings are measured outward from the boundary, not from a centroid**
(decision D3). A 40 000 ha property and a 12 ha one have nothing comparable
about their centroids, but "the first 500 m outside the fence" means the same
thing for both.

**Everything here is local** — shapely and pyproj, no Earth Engine. That is not
an optimisation detail: it means the rings are on the map within milliseconds of
the boundary arriving, while the EE work is still running
(doc/02-architecture.md §4).
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Sequence, Tuple

from pyproj import CRS, Transformer
from shapely.geometry import box, mapping, shape, Point
from shapely.ops import transform as shapely_transform

from ..config.settings import (
    AREA_DELTA_FLAG_HA,
    AREA_DELTA_FLAG_PCT,
    RING_RADII_M,
)

logger = logging.getLogger(__name__)

WGS84 = CRS.from_epsg(4326)

#: Equal-area, continental. Areas are computed here and nowhere else — a
#: property area that disagrees with the cadastre because of a projection
#: shortcut is exactly the error Camposcope cannot afford (doc/06 §2).
#: This is the Albers projection IBGE itself measures areas in, on SIRGAS 2000 (GRS80): "Malha
#: Municipal Digital e Áreas Territoriais 2024, Notas metodológicas 01/2025", Apêndice B. IBGE also
#: shifts the origin (5 000 000, 10 000 000), which moves coordinates and changes no area.
#: UTM is used only beside the declared area (``area_utm_ha``): it keeps shapes, not areas, and is off by -0.08 % on a zone's central
#: meridian to about +0.2 % at its edge near the Equator.
BRAZIL_EQUAL_AREA = CRS.from_proj4(
    "+proj=aea +lat_1=-2 +lat_2=-22 +lat_0=-12 +lon_0=-54 "
    "+x_0=0 +y_0=0 +ellps=GRS80 +units=m +no_defs"
)


@dataclass(frozen=True)
class Zone:
    """One geometry an analysis runs over.

    ``geojson`` is a plain dict in EPSG:4326 — constraint C2: no ``ee.Geometry``
    ever reaches application state.
    """

    key: str        # "imovel" | "ring_500m" | …
    label: str      # "Imóvel" | "0–500 m" | …
    kind: str       # "property" | "ring"
    geojson: Dict[str, Any]
    area_ha: float
    radius_m: Optional[int] = None

    def to_row(self) -> Dict[str, Any]:
        return {
            "zone_key": self.key,
            "zone_label": self.label,
            "zone_kind": self.kind,
            "radius_m": self.radius_m,
            "area_ha": round(self.area_ha, 4),
        }


# --------------------------------------------------------------------------- #
# Projection
# --------------------------------------------------------------------------- #
def _utm_crs_for(lon: float, lat: float) -> CRS:
    """The UTM zone containing this point.

    Buffering happens in UTM rather than the equal-area CRS because a buffer
    must preserve *distance* — "500 m from the fence" has to be 500 m in every
    direction. Areas are then measured in the equal-area CRS, which preserves
    the other thing. Using one projection for both would get one of them wrong.
    """
    zone = int((lon + 180) // 6) + 1
    epsg = (32600 if lat >= 0 else 32700) + zone
    return CRS.from_epsg(epsg)


def _transformer(src: CRS, dst: CRS) -> Transformer:
    return Transformer.from_crs(src, dst, always_xy=True)


def _reproject(geom, src: CRS, dst: CRS):
    return shapely_transform(_transformer(src, dst).transform, geom)


def synthetic_square_geojson(lat: float, lon: float,
                             area_ha: float = 500.0) -> Dict[str, Any]:
    """A square of exactly ``area_ha``, centred on ``(lat, lon)``, north-aligned.

    The fallback analysis area for a click that lands on no CAR registration
    — ported from the Canada page's own version of this function
    (``canada/services/zones.py``), which exists for the same reason there:
    Crown land with no parcel. Here it is a click inside Brazil where SICAR
    has nothing registered. Rather than refuse the click (there is real
    land-cover, forest and biomass signal to show, the same as everywhere
    else) or invent a boundary that looks authoritative, this hands back an
    explicitly synthetic square: round in area, obviously not a legal
    registration, centred exactly where the user clicked.

    Built in the point's own local UTM zone so "500 ha" means 500 ha there —
    same reasoning ``build_zones`` applies to buffering, and the same zone
    lookup it uses. North-aligned rather than rotated to any real boundary,
    because there is no boundary here to align to.
    """
    side_m = (area_ha * 10_000.0) ** 0.5
    half = side_m / 2.0

    utm = _utm_crs_for(lon, lat)
    to_utm = _transformer(WGS84, utm).transform
    to_wgs = _transformer(utm, WGS84).transform

    center_utm = shapely_transform(to_utm, Point(lon, lat))
    cx, cy = center_utm.x, center_utm.y
    square_utm = box(cx - half, cy - half, cx + half, cy + half)
    square_wgs = shapely_transform(to_wgs, square_utm)
    return mapping(square_wgs)


def centroid(geojson: Dict[str, Any]) -> List[float]:
    """``[lat, lon]`` of the centroid, with the five decimals an address carries; empty when there
    is no geometry."""
    if not geojson:
        return []
    point = shape(geojson).centroid
    return [] if point.is_empty else [round(point.y, 5), round(point.x, 5)]


def area_ha(geojson: Dict[str, Any]) -> float:
    """Geometric area in hectares, in an equal-area projection.

    What every zone and analysis uses. The comparison with the cadastre's **declared**
    ``area`` (decision D6) uses :func:`area_utm_ha`, and never replaces it.
    """
    geom = shape(geojson)
    projected = _reproject(geom, WGS84, BRAZIL_EQUAL_AREA)
    return projected.area / 10_000.0


def utm_zone(geojson: Dict[str, Any]) -> str:
    """The UTM zone the property is measured in, as written in Brazil: ``"21 S"``."""
    c = shape(geojson).centroid
    return f"{int((c.x + 180) // 6) + 1} {'S' if c.y < 0 else 'N'}"


def area_utm_ha(geojson: Dict[str, Any]) -> float:
    """Area in UTM on SIRGAS 2000, in the zone of the centroid: how a CAR area is usually measured,
    so the one to set beside the declared area. Off by -0.08 % to about +0.2 % from the true area."""
    number, half = utm_zone(geojson).split()
    utm = CRS.from_proj4(f"+proj=utm +zone={number} {'+south ' if half == 'S' else ''}+ellps=GRS80 +units=m +no_defs")
    return _reproject(shape(geojson), WGS84, utm).area / 10_000.0


def area_local_ha(geojson: Dict[str, Any]) -> float:
    """Area in a local geodetic system, as Incra requires for certified properties (Norma Técnica
    para Georreferenciamento de Imóveis Rurais, 3ª ed., item 4.6): east and north in the plane that
    touches the ellipsoid at the mean of the vertices.

    CAR outlines carry no altitude, so the plane is at sea level. Incra's uses the altitude of the
    vertices, which adds about 0.03 % for each 1000 m.
    """
    geom = shape(geojson)
    # A closed ring repeats its first vertex; the mean counts it once.
    points = [p for poly in getattr(geom, "geoms", [geom]) for ring in (poly.exterior, *poly.interiors)
              for p in ring.coords[:-1]]
    lon = sum(p[0] for p in points) / len(points)
    lat = sum(p[1] for p in points) / len(points)
    local = Transformer.from_pipeline(
        "+proj=pipeline +step +proj=unitconvert +xy_in=deg +xy_out=rad +step +proj=cart +ellps=GRS80 "
        f"+step +proj=topocentric +ellps=GRS80 +lon_0={lon} +lat_0={lat} +h_0=0")

    def plane(x, y, z=None):
        east, north, _up = local.transform(x, y, [0.0] * len(x))
        return east, north

    return shapely_transform(plane, geom).area / 10_000.0


# --------------------------------------------------------------------------- #
# Area reconciliation  (decision D6)
# --------------------------------------------------------------------------- #
@dataclass(frozen=True)
class AreaCheck:
    """Declared vs. computed, and whether the gap is worth showing.

    The disagreement is information — one of the few things Camposcope can say
    that a plain CAR extract cannot.
    """

    declared_ha: float
    computed_ha: float      # in UTM, as the declared one usually is
    local_ha: float = 0.0   # in the local geodetic system
    zone: str = ""

    @property
    def delta_ha(self) -> float:
        return self.computed_ha - self.declared_ha

    @property
    def delta_pct(self) -> float:
        if not self.declared_ha:
            return 0.0
        return 100.0 * self.delta_ha / self.declared_ha

    @property
    def flagged(self) -> bool:
        """Above 2 % *or* 5 ha, whichever is larger (open question in D6)."""
        threshold_ha = max(AREA_DELTA_FLAG_HA,
                           abs(self.declared_ha) * AREA_DELTA_FLAG_PCT / 100.0)
        return abs(self.delta_ha) > threshold_ha


def check_area(declared_ha: float, geojson: Dict[str, Any]) -> AreaCheck:
    return AreaCheck(declared_ha=float(declared_ha), computed_ha=area_utm_ha(geojson),
                     local_ha=area_local_ha(geojson), zone=utm_zone(geojson))


# --------------------------------------------------------------------------- #
# Zones
# --------------------------------------------------------------------------- #
def _ring_label(inner_m: int, outer_m: int) -> str:
    def fmt(m: int) -> str:
        return f"{m} m" if m < 1000 else f"{m / 1000:g} km".replace(".", ",")
    return f"{fmt(inner_m)} – {fmt(outer_m)}" if inner_m else f"0 – {fmt(outer_m)}"


def _ring_key(outer_m: int) -> str:
    return f"ring_{outer_m}m" if outer_m < 1000 else f"ring_{outer_m // 1000}km"


def build_zones(
    property_geojson: Dict[str, Any],
    *,
    radii_m: Sequence[int] = tuple(RING_RADII_M),
    property_label: str = "Imóvel",
) -> List[Zone]:
    """The property, then one true ring per radius.

    Rings are **true rings**: each excludes the property and every smaller ring,
    so their areas are disjoint and can be summed or compared without
    double-counting. Buffering is done in the property's own UTM zone and the
    result converted back to 4326.
    """
    geom = shape(property_geojson)
    if geom.is_empty:
        raise ValueError("Geometria do imóvel vazia.")
    if not geom.is_valid:
        # A self-declared polygon can be self-intersecting; buffer(0) is the
        # standard repair and is preferable to refusing to analyse the property.
        logger.warning("Property geometry invalid; repairing with buffer(0)")
        geom = geom.buffer(0)

    centroid = geom.centroid
    utm = _utm_crs_for(centroid.x, centroid.y)
    to_utm = _transformer(WGS84, utm).transform
    to_wgs = _transformer(utm, WGS84).transform

    geom_utm = shapely_transform(to_utm, geom)

    zones: List[Zone] = [
        Zone(
            key="imovel",
            label=property_label,
            kind="property",
            geojson=mapping(geom),
            area_ha=area_ha(property_geojson),
        )
    ]

    previous = geom_utm
    for radius in sorted(int(r) for r in radii_m):
        grown = geom_utm.buffer(radius)
        ring_utm = grown.difference(previous)
        previous = grown
        if ring_utm.is_empty:
            continue
        ring_wgs = shapely_transform(to_wgs, ring_utm)
        ring_geojson = mapping(ring_wgs)
        inner = 0 if len(zones) == 1 else sorted(radii_m)[len(zones) - 2]
        zones.append(
            Zone(
                key=_ring_key(radius),
                label=_ring_label(int(inner), radius),
                kind="ring",
                geojson=ring_geojson,
                area_ha=area_ha(ring_geojson),
                radius_m=radius,
            )
        )

    return zones


# --------------------------------------------------------------------------- #
# Overlaps  (decision D7)
# --------------------------------------------------------------------------- #
def overlap_areas(
    property_geojson: Dict[str, Any],
    others: Sequence[Tuple[str, Dict[str, Any]]],
) -> List[Dict[str, Any]]:
    """How much of this property each neighbouring registration covers.

    Overlapping registrations are the normal state of a self-declared cadastre
    (doc/05 §5.2). They are listed, with their areas, and never dissolved.
    Results are sorted by overlapping area, largest first, and entries that
    touch only at an edge are dropped.
    """
    base = shape(property_geojson)
    if not base.is_valid:
        base = base.buffer(0)
    base_ha = area_ha(property_geojson)

    rows: List[Dict[str, Any]] = []
    for code, other_geojson in others:
        if not other_geojson:
            continue
        other = shape(other_geojson)
        if not other.is_valid:
            other = other.buffer(0)
        inter = base.intersection(other)
        if inter.is_empty or inter.area == 0:
            continue
        inter_ha = area_ha(mapping(inter))
        if inter_ha <= 0:
            continue
        rows.append({
            "cod_imovel": code,
            "overlap_ha": round(inter_ha, 4),
            "overlap_pct_do_imovel": round(100.0 * inter_ha / base_ha, 2) if base_ha else 0.0,
        })

    rows.sort(key=lambda r: r["overlap_ha"], reverse=True)
    return rows


def overlap_shape(property_geojson: Dict[str, Any],
                  others: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    """The part of this property that any of ``others`` covers, for drawing; empty when none does.
    Polygons only: a shared border leaves lines, which are not an overlap."""
    from shapely.ops import unary_union

    def sound(geojson):
        geom = shape(geojson)
        return geom if geom.is_valid else geom.buffer(0)

    base = sound(property_geojson)
    met = unary_union([base.intersection(sound(o)) for o in others if o])
    parts = [g for g in getattr(met, "geoms", [met]) if g.geom_type in ("Polygon", "MultiPolygon")
             and not g.is_empty]
    return mapping(unary_union(parts)) if parts else {}


__all__ = [
    "Zone", "AreaCheck",
    "build_zones", "area_ha", "check_area", "overlap_areas", "overlap_shape",
    "synthetic_square_geojson",
]
