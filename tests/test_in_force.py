"""Cancelled (CA) and rectified (RE) registrations are never shown (doc/10-open-decisions.md, D7)."""

from __future__ import annotations

import asyncio

import pytest

from camposcope.config import sicar as vocab
from camposcope.services import sicar

CODE = "MT-5108501-CBE0F5EDD27A4D7888E7392EA7D44793"
GEO = {"type": "Polygon", "coordinates": [[[-55, -12], [-55, -12.1], [-55.1, -12], [-55, -12]]]}


def _feature(status="AT", code=CODE, area=1.0):
    return {"properties": {"cod_imovel": code, "uf": "MT", "status_imovel": status, "area": area}, "geometry": GEO}


@pytest.fixture()
def server(monkeypatch):
    sent, answer = [], {"features": [_feature()]}

    def get(params):
        sent.append(params)
        return type("R", (), {"text": '<x numberMatched="3"/>', "json": lambda self: answer})()

    monkeypatch.setattr(sicar, "_get", get)
    sicar.clear_cache()
    yield sent, answer
    sicar.clear_cache()


def test_every_search_leaves_them_out(server):
    sent, _ = server
    record = sicar.by_code(CODE)
    sent.clear()
    sicar.at_point(-12.05, -55.05, "MT")
    sicar.overlapping(record)
    sicar.count_in_municipio("MT", 5108501)
    sicar.list_in_municipio("MT", 5108501)
    assert len(sent) == 4 and all(p["cql_filter"].endswith(" AND " + vocab.IN_FORCE) for p in sent)
    assert sicar.wms_layer_spec("MT")["cql_filter"] == vocab.IN_FORCE


@pytest.mark.parametrize("status", vocab.HIDDEN_STATUS)
def test_the_code_of_a_hidden_one_says_why(server, status):
    server[1]["features"] = [_feature(status)]
    with pytest.raises(sicar.SicarError, match="cancelado ou substituído"):
        sicar.by_code(CODE)


def test_the_relay_filters_the_map_images_too():
    from tests.test_car_tiles import _relay
    from urllib.parse import parse_qs

    assert parse_qs(_relay().tile_query("/tile/mt/12/1416/2190.png"))["cql_filter"] == [vocab.IN_FORCE]


def _click(monkeypatch, found):
    from camposcope.state._imovel import ImovelMixin

    class Page:
        lang = "pt"
        candidates: list = []
        opened = None
        run_history = mint_analysis_layer = write_address = load_overlaps = None
        _summary = staticmethod(ImovelMixin._summary)

        async def __aenter__(self): return self
        async def __aexit__(self, *a): return None
        def _adopt(self, record): self.opened = record.cod_imovel
        def _adopt_square(self, lat, lon): self.opened = "square"

    monkeypatch.setattr(sicar, "at_point", lambda *a: found)
    page = Page()
    handler = ImovelMixin.__dict__["select_at_point"]
    asyncio.run(getattr(handler, "fn", handler)(page, -12.5, -55.5))
    return page


def test_a_click_on_several_opens_the_first_and_offers_all(monkeypatch):
    two = [sicar.Imovel.from_feature(_feature(code=c, area=a), "") for c, a in (("big", 90), ("small", 5))]
    page = _click(monkeypatch, two)
    assert page.opened == "big" and [c["cod_imovel"] for c in page.candidates] == ["big", "small"]


def test_a_click_on_one_or_none_offers_nothing(monkeypatch):
    one = [sicar.Imovel.from_feature(_feature(code="only"), "")]
    assert (_click(monkeypatch, one).opened, _click(monkeypatch, one).candidates) == ("only", [])
    assert _click(monkeypatch, []).opened == "square"
