"""The card "what to check in the record" (services/checklist.py) and its sheet (services/sheet.py)."""

from __future__ import annotations

import io
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from camposcope.services import checklist as ck  # noqa: E402
from camposcope.services import sheet, zones  # noqa: E402

DEMO = json.loads((ROOT / "data" / "demonstracao" / "camposcope.json").read_text())
CODE = DEMO["imovel"]["cod_imovel"]


def record(**kw):
    out = {k: v for k, v in DEMO["imovel"].items() if k != "geometry"}
    return {**out, "kind": "imovel", "data_atualizacao": "", "queried_at": "2026-12-30T12:00:00Z", **kw}


def points(lang="pt", imovel=None, declared=61.19, computed=61.20, overlaps=(), checked=True, error=""):
    rows = ck.checklist(imovel or record(), declared_ha=declared, computed_ha=computed, overlaps=list(overlaps),
                        overlaps_checked=checked, overlaps_error=error, lang=lang)
    return {r["key"]: r for r in rows}


def over(ha, pct, code="X"):
    return {"cod_imovel": code, "overlap_ha": ha, "overlap_pct_do_imovel": pct}


def test_the_two_languages_have_the_same_words():
    assert set(ck.words("pt")) == set(ck.words("en"))


def test_nothing_for_a_square_or_no_selection():
    assert points(imovel=record(kind="square")) == {}
    assert ck.checklist({}, declared_ha=0, computed_ha=0, overlaps=[], overlaps_checked=False,
                        overlaps_error="") == []


@pytest.mark.parametrize("declared,computed,state", [
    (61.19, 61.20, "same"), (10, 14, "look"), (14, 10, "look"), (1.0, 1.05, "same"), (1000, 1030, "look"),
    (1000, 1015, "same")])
def test_area_gap_counts_on_a_small_farm_too(declared, computed, state):
    assert points(declared=declared, computed=computed)["area"]["state"] == state


def test_the_area_sentence_adds_up_and_names_the_direction():
    row = points(declared=10, computed=14)["area"]
    assert "10,00 ha" in row["text"] and "14,00 ha: 4,00 ha a mais" in row["text"]
    assert "4,00 ha a menos" in points(declared=14, computed=10)["area"]["text"]


def test_overlap_states_are_never_confused():
    assert points()["overlap"]["state"] == "same"
    assert points(checked=False)["overlap"]["state"] == "wait"
    assert points(checked=False, error="timeout")["overlap"]["state"] == "unknown"
    assert points(overlaps=[over(0.0, 0.0)])["overlap"]["state"] == "same"      # only touches


def test_overlaps_count_and_name_no_neighbour():
    row = points(overlaps=[over(0.09, 0.15, "MT-B"), over(59.9, 97.88, "MT-C")])["overlap"]
    assert row["text"].startswith("2 outros cadastros") and "59,90 ha, ou 98% da área" in row["text"]
    assert "MT-" not in row["text"] + row["action"]
    small = points(overlaps=[over(0.02, 0.03)])["overlap"]
    assert "menos de 0,1%" in small["text"] and "pedaço pequeno" in small["action"]


@pytest.mark.parametrize("code,state", [("AT", "info"), ("PE", "look"), ("SU", "look"), ("CA", "look"), ("ZZ", "info")])
def test_status(code, state):
    row = points(imovel=record(status_imovel=code))["status"]
    assert row["state"] == state
    assert "{" not in row["text"] + row["action"]


def test_the_condition_is_quoted_as_it_is():
    said = "Analisado, aguardando regularização ambiental (Lei nº 12.651/2012)"
    for lang in ("pt", "en"):
        assert f"«{said}»" in points(lang, imovel=record(condicao=said))["stage"]["text"]


def test_what_is_worth_a_look_comes_first():
    rows = ck.checklist(record(status_imovel="PE"), declared_ha=10, computed_ha=14, overlaps=[over(5, 35)],
                        overlaps_checked=True, overlaps_error="", lang="pt")
    states = [r["state"] for r in rows]
    assert states == sorted(states, key=["look", "wait", "unknown", "same", "info"].index)
    assert states[:3] == ["look"] * 3


def test_no_verdict_and_no_jargon():
    """C4, and the plain-language rule: short sentences, none of the analyst's words."""
    for lang in ("pt", "en"):
        text = " ".join(ck.words(lang).values())
        assert not re.search(r"geometria|polígono|perímetro|centroide|geometry|polygon|irregular|compliant|em dia",
                             text, re.I)
        for sentence in re.split(r"(?<=[.!?:])\s", text):
            assert len(sentence.split()) <= 30, sentence


def test_overlap_shape_is_the_covered_part_only():
    others = [o["geometry"] for o in DEMO["sobrepostos"]]
    home = DEMO["imovel"]["geometry"]
    got = zones.area_ha(zones.overlap_shape(home, others))
    biggest = max(o["overlap_ha"] for o in DEMO["sobrepostos"])
    assert biggest * 0.99 <= got <= zones.area_ha(home) * 1.001
    assert zones.overlap_shape(home, []) == {}


# --------------------------------------------------------------------------- #
# The sheet
# --------------------------------------------------------------------------- #
@pytest.fixture
def no_network(monkeypatch):
    from camposcope.services import ee_client, sicar

    def down(*a, **k):
        raise RuntimeError("down")
    monkeypatch.setattr(ee_client, "get_ee", down)
    monkeypatch.setattr(sicar, "by_code", down)


def request(lang="pt", **kw):
    rows = ck.checklist(record(**kw), declared_ha=10, computed_ha=14,
                        overlaps=[over(5, 35), over(0.2, 1.4)], overlaps_checked=True, overlaps_error="", lang=lang)
    return sheet.SheetRequest(imovel=record(**kw), points=rows, outline=DEMO["imovel"]["geometry"], overlapped=True,
                              address={"car": CODE, "lat": -12.1, "lon": -55.2, "lang": lang}, lang=lang)


@pytest.mark.parametrize("lang", ["pt", "en"])
@pytest.mark.parametrize("status", ["AT", "PE", "SU"])
def test_the_sheet_is_one_full_page_even_at_its_longest(no_network, lang, status):
    req = request(lang, status_imovel=status, data_atualizacao="2024-03-01T00:00:00Z",
                  municipio="Vila Bela da Santíssima Trindade",
                  condicao="Analisado, em conformidade com a Lei nº 12.651/2012, passível de emissão de Cotas de "
                           "Reserva Ambiental, aguardando atendimento a outras restrições")
    comp, credit = sheet._map(req)
    when = datetime(2026, 12, 30, tzinfo=timezone.utc)
    _, room = sheet._draw(req, comp, credit, sheet.MIN_TEXT_PT, when)
    assert room >= 0
    data = sheet.build(req, when)
    assert data.startswith(b"%PDF") and data.count(b"/Type /Page\n") == 1


def test_the_link_on_the_sheet_opens_the_property():
    assert sheet.link_of(request()).endswith(f"/?car={CODE}&lat=-12.1&lon=-55.2&lang=pt")


def test_the_card_is_on_the_page_twice_with_different_ids():
    src = (ROOT / "camposcope" / "pages" / "index.py").read_text()
    assert sorted(re.findall(r'checklist_card\("(\w+)"\)', src)) == ["sheet", "side"]


def test_choosing_a_property_asks_for_its_overlaps():
    """They were once looked up by the report alone, so the page never showed one."""
    src = (ROOT / "camposcope" / "state" / "_imovel.py").read_text()
    assert src.count("self.__class__.load_overlaps") == 3


def test_the_public_service_never_blocks_the_other_visitors():
    for name in ("_imovel.py", "_zones.py"):
        src = (ROOT / "camposcope" / "state" / name).read_text()
        body = src[src.index("class "):]
        assert not re.search(r"= sicar\.(by_code|at_point|count_in|list_in)|= lookup_overlaps", body)


@pytest.mark.parametrize("computed", [61.20, 70.0])
def test_the_local_area_is_told_with_its_condition(computed):
    rows = {r["key"]: r for r in ck.checklist(record(), declared_ha=61.19, computed_ha=computed, local_ha=61.27,
                                              overlaps=[], overlaps_checked=True, overlaps_error="", lang="pt")}
    assert "61,27 ha" in rows["area"]["action"] and "pode ser" in rows["area"]["action"]


# --- the land in 2008 --------------------------------------------------------
def spot_summary(first="2008-05-22", last="2008-06-11", before=100.0, covered=100.0):
    return {"has_coverage": True, "covered_pct": covered, "date_min": first, "date_max": last,
            "pre_cutoff_pct": before, "cutoff": "2008-07-22"}


@pytest.mark.parametrize("summary,said", [
    (spot_summary(), "É tudo de antes"),
    (spot_summary("2008-10-11", "2008-10-11", 0.0, 35.0), "é tudo de depois"),
    (spot_summary("2008-04-12", "2008-07-26", 45.0), "45% é de antes"),
    (spot_summary("2008-04-12", "2008-07-26", 99.9), "99% é de antes"),
    ({"has_coverage": False}, "Não há imagem"),
])
def test_2008_image_never_goes_without_its_dates(summary, said):
    text = ck.land_2008(summary, "pt")
    assert said in text
    if summary["has_coverage"]:
        assert "2008" in text and ("35%" in text) == (summary["covered_pct"] == 35.0)


@pytest.mark.parametrize("lang", ["pt", "en"])
def test_2008_words_give_no_verdict(lang):
    said = " ".join(v for k, v in ck.words(lang).items() if k.startswith("y2008")).lower()
    for word in ("consolidad", "irregular", "passivo", "regulariz", "illegal", "ilegal"):
        assert word not in said


def test_2008_page_is_added_only_with_both_images(no_network):
    import io
    from datetime import datetime, timezone

    from PIL import Image
    req = request()
    comp, credit = sheet._map(req)
    when = datetime(2026, 12, 30, tzinfo=timezone.utc)
    picture = io.BytesIO()
    Image.new("RGB", (comp.view.px_w, comp.view.px_h), "#557755").save(picture, "JPEG")
    old = sheet._map(req)[0]
    old.backdrop = picture.getvalue()
    pages = lambda: sheet._draw(req, comp, credit, 10, when, (old, "x"))[0].count(b"/Type /Page\n")   # noqa: E731
    assert pages() == 1
    comp.backdrop = picture.getvalue()
    assert pages() == 2
    assert sheet._map_2008(req) is None         # Earth Engine is down here: the sheet goes on without it
