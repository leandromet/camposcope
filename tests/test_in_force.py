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

    def get(params, **kw):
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


def _give(found):
    if isinstance(found, Exception):
        raise found
    return found


def _click(monkeypatch, found):
    from camposcope.state._imovel import ImovelMixin

    class Page:
        lang = "pt"
        candidates: list = []
        opened = None
        car_offline = False
        run_history = mint_analysis_layer = write_address = load_overlaps = run_recover = None
        _summary = staticmethod(ImovelMixin._summary)

        async def __aenter__(self): return self
        async def __aexit__(self, *a): return None
        def _adopt(self, record): self.opened = record.cod_imovel
        def _adopt_square(self, lat, lon): self.opened = "square"

    monkeypatch.setattr(sicar, "at_point", lambda *a: _give(found))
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


def test_a_silent_car_gives_the_square_and_says_so(monkeypatch):
    page = _click(monkeypatch, sicar.SicarDown("no answer"))
    assert (page.opened, page.car_offline) == ("square", True)
    page = _click(monkeypatch, [])
    assert (page.opened, page.car_offline) == ("square", False)


class _Session:
    def __init__(self):
        self.calls, self.timeouts = 0, []

    def get(self, url, **kw):
        self.calls += 1
        self.timeouts.append(kw["timeout"])
        raise sicar.requests.ConnectTimeout("silent")


def test_a_click_tries_once_and_then_waits_a_minute(monkeypatch):
    session = _Session()
    monkeypatch.setattr(sicar, "get_session", lambda: session)
    monkeypatch.setattr(sicar, "SICAR_RELAY", "")
    monkeypatch.setattr(sicar.time, "sleep", lambda s: None)
    sicar.forget_outage()
    for _ in range(3):
        with pytest.raises(sicar.SicarDown):
            sicar._get({}, quick=True)
    assert session.calls == 1 and session.timeouts == [sicar._QUICK_TIMEOUT]
    with pytest.raises(sicar.SicarDown):        # a search by code still asks, twice
        sicar._get({})
    assert session.calls == 3
    sicar.forget_outage()                       # "ask again"
    with pytest.raises(sicar.SicarDown):
        sicar._get({}, quick=True)
    assert session.calls == 4
    assert not sicar._LOCK.locked()
    sicar.forget_outage()


def test_ask_again_forgets_the_outage_and_clicks_the_same_place(monkeypatch):
    from camposcope.state._imovel import ImovelMixin

    class Page:
        address_point = [-12.5, -55.5]
        select_at_point = staticmethod(lambda lat, lon: ("click", lat, lon))

    monkeypatch.setattr(sicar, "_down_until", sicar.time.monotonic() + 60)
    handler = ImovelMixin.__dict__["retry_car"]
    assert getattr(handler, "fn", handler)(Page()) == ("click", -12.5, -55.5)
    assert sicar._down_until == 0.0
