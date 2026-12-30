"""Zone construction: rings are disjoint, areas are real, overlaps are found."""

from __future__ import annotations

import math

import pytest

from camposcope.services import zones

#: A 1° × 1° box would be enormous; this is roughly 1 km square near Vera/MT,
#: which keeps the numbers checkable by hand.
SQUARE = {
    "type": "Polygon",
    "coordinates": [[
        [-55.500, -12.500], [-55.491, -12.500],
        [-55.491, -12.491], [-55.500, -12.491], [-55.500, -12.500],
    ]],
}


def test_area_is_plausible():
    # ~0.009° ≈ 0.98 km on each side at this latitude → ~97 ha.
    ha = zones.area_ha(SQUARE)
    assert 90 < ha < 105, ha


def test_rings_are_disjoint_and_ordered():
    zs = zones.build_zones(SQUARE, radii_m=(500, 1000))
    assert [z.key for z in zs] == ["imovel", "ring_500m", "ring_1km"]
    assert zs[0].kind == "property"
    assert all(z.kind == "ring" for z in zs[1:])
    # A true ring excludes everything inside it, so each is larger than the
    # property but they do not nest.
    from shapely.geometry import shape
    a, b = shape(zs[1].geojson), shape(zs[2].geojson)
    assert a.intersection(b).area < 1e-12


def test_ring_areas_sum_to_the_buffer():
    """property + ring(500) must equal a 500 m buffer of the property."""
    zs = zones.build_zones(SQUARE, radii_m=(500,))
    total = zs[0].area_ha + zs[1].area_ha

    from shapely.geometry import mapping, shape
    from shapely.ops import transform as shp_transform
    from pyproj import Transformer

    to_utm = Transformer.from_crs(zones.WGS84, zones._utm_crs_for(-55.4955, -12.4955),
                                  always_xy=True).transform
    from_utm = Transformer.from_crs(zones._utm_crs_for(-55.4955, -12.4955), zones.WGS84,
                                    always_xy=True).transform
    buffered = shp_transform(from_utm, shp_transform(to_utm, shape(SQUARE)).buffer(500))
    assert math.isclose(total, zones.area_ha(mapping(buffered)), rel_tol=1e-6)


def test_area_check_flags_a_real_disagreement():
    computed = zones.area_ha(SQUARE)
    assert not zones.check_area(computed, SQUARE).flagged
    assert zones.check_area(computed * 1.5, SQUARE).flagged


def test_overlap_is_reported_with_its_share():
    half = {
        "type": "Polygon",
        "coordinates": [[
            [-55.4955, -12.500], [-55.491, -12.500],
            [-55.491, -12.491], [-55.4955, -12.491], [-55.4955, -12.500],
        ]],
    }
    rows = zones.overlap_areas(SQUARE, [("MT-0000000-" + "A" * 32, half)])
    assert len(rows) == 1
    assert 45 < rows[0]["overlap_pct_do_imovel"] < 55


@pytest.mark.parametrize("lat,lon", [(2.8, -60.7), (-1.4, -48.01), (-15.8, -48.01), (-30.0, -51.0), (-33.6, -53.4)])
def test_area_is_the_one_ibge_measures_and_the_ellipsoid_has(lat, lon):
    """IBGE's own Albers on SIRGAS 2000 (Áreas Territoriais 2024, Apêndice B), from Roraima to Chuí."""
    from pyproj import CRS, Geod
    from shapely.geometry import shape

    ibge = CRS.from_proj4("+proj=aea +lat_0=-12 +lon_0=-54 +lat_1=-2 +lat_2=-22 +x_0=5000000 "
                          "+y_0=10000000 +ellps=GRS80 +units=m +no_defs")
    square = zones.synthetic_square_geojson(lat, lon, 100.0)
    ours = zones.area_ha(square)
    assert math.isclose(ours, zones._reproject(shape(square), zones.WGS84, ibge).area / 1e4, rel_tol=1e-9)
    true = abs(Geod(ellps="GRS80").geometry_area_perimeter(shape(square))[0]) / 1e4
    assert math.isclose(ours, true, rel_tol=1e-6)


@pytest.mark.parametrize("lat,lon", [(2.8, -60.7), (-1.4, -48.01), (-15.8, -47.9), (-30.0, -53.99), (-33.6, -53.4)])
def test_local_system_area_is_the_true_one_and_utm_is_the_official_grid(lat, lon):
    from pyproj import CRS, Geod
    from shapely.geometry import shape

    square = zones.synthetic_square_geojson(lat, lon, 100.0)
    true = abs(Geod(ellps="GRS80").geometry_area_perimeter(shape(square))[0]) / 1e4
    assert math.isclose(zones.area_local_ha(square), true, rel_tol=1e-6)
    number, half = zones.utm_zone(square).split()
    epsg = (31960 if half == "S" else 31954) + int(number)          # SIRGAS 2000 / UTM
    official = zones._reproject(shape(square), zones.WGS84, CRS.from_epsg(epsg)).area / 1e4
    assert math.isclose(zones.area_utm_ha(square), official, rel_tol=1e-9)


def test_declared_is_compared_in_utm():
    check = zones.check_area(100.0, SQUARE)
    assert check.computed_ha == zones.area_utm_ha(SQUARE) and check.local_ha == zones.area_local_ha(SQUARE)


def test_local_area_takes_holes_and_several_parts():
    from shapely.geometry import MultiPolygon, Polygon, mapping
    holed = Polygon([(-55, -12), (-54.98, -12), (-54.98, -11.98), (-55, -11.98)],
                    [[(-54.995, -11.995), (-54.99, -11.995), (-54.99, -11.99), (-54.995, -11.99)]])
    both = mapping(MultiPolygon([holed, Polygon([(-54.9, -12), (-54.89, -12), (-54.89, -11.99)])]))
    assert math.isclose(zones.area_local_ha(both), zones.area_ha(both), rel_tol=1e-5)
