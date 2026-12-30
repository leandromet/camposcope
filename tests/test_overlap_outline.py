"""A detailed boundary must still find its neighbours (HTTP 414 otherwise)."""

from __future__ import annotations

import math
from urllib.parse import quote_plus

import pytest
from shapely import wkt as W
from shapely.geometry import MultiPolygon, Point, box, mapping

from camposcope.services import sicar


def _wavy(n, r=0.03, cx=-55.0, cy=-12.0):
    from shapely.geometry import Polygon
    return Polygon([(cx + (r + 0.002 * math.sin(40 * t)) * math.cos(t), cy + (r + 0.002 * math.sin(40 * t)) * math.sin(t))
                    for t in (2 * math.pi * i / n for i in range(n))])


def test_a_short_outline_is_sent_as_it_is():
    g = box(-55, -12, -54.9, -11.9)
    assert sicar._query_outline(g) == (g.wkt, True)


@pytest.mark.parametrize("geom", [
    _wavy(400), _wavy(5000),
    MultiPolygon([_wavy(900), _wavy(900, cx=-54.8)]),
    MultiPolygon([Point(-55 + i * 0.01, -12 + j * 0.01).buffer(0.003) for i in range(12) for j in range(12)]),
])
def test_a_long_outline_fits_and_still_covers_the_property(geom):
    text, exact = sicar._query_outline(geom)
    assert not exact
    assert len(quote_plus(text)) <= sicar._MAX_WKT_CHARS
    assert W.loads(text).covers(geom)


def test_neighbours_only_near_the_property_are_left_out(monkeypatch):
    geom = _wavy(2000)
    record = sicar.Imovel.from_feature({"properties": {"cod_imovel": "own", "uf": "MT"}, "geometry": mapping(geom)}, "")
    sent = {}

    def fake(params):
        sent.update(params)
        def f(code, g):
            return {"properties": {"cod_imovel": code, "uf": "MT"}, "geometry": mapping(g)}
        far = geom.bounds[2]
        return {"features": [f("own", geom), f("over", box(-55, -12, -54.9, -11.9)), f("near", box(far + 1e-5, -12, far + 0.1, -11.9))]}

    monkeypatch.setattr(sicar, "_get_json", fake)
    sicar.clear_cache()
    assert [o.cod_imovel for o in sicar.overlapping(record)] == ["over"]
    assert len(quote_plus(sent["cql_filter"])) < 7000
    sicar.clear_cache()
