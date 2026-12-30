"""What is worth checking in a CAR record, in plain words, and the official way to correct it.

For the person whose land it is, not for an analyst. Every point is read from the public record or
measured on its polygon; none is a finding. Constraint **C4** holds: ``condicao`` is quoted, the
status is given its official name, and nothing here says whether the property is regular. What this
page cannot see (:data:`UNSEEN`) is said beside what it can.

The rules of the process are the government's own, read on 30 December 2026:

* status, stages, who analyses, no corrections during the analysis unless the agency asks:
  https://www.gov.br/car/pt-br/canais_atendimento/perguntas-frequentes/retificacao-de-car-e-acompanhamento-da-inscricao-e-da-analise
* "Retifique seu CAR", which sends each state to its own system:
  https://www.gov.br/car/pt-br/assuntos/sicar-federal-orientacoes-de-uso
* a suspended record cannot be corrected online:
  https://www.gov.br/gestao/pt-br/assuntos/meu-imovel-rural/fique-em-dia/car-suspenso-cancelado
* redrawing the outline only to escape an overlap does not work:
  https://www.gov.br/gestao/pt-br/assuntos/meu-imovel-rural/fique-em-dia/sobreposicao-floresta-tipo-b
* up to four fiscal modules: Lei 12.651/2012, art. 3º, V and parágrafo único; a change of owner or
  holder has to be updated: Decreto 7.830/2012, art. 6º, § 3º.
"""

from __future__ import annotations

from typing import Any, Dict, List, Mapping, Sequence

from ..report_kit.text import fmt_date, fmt_num

CAR_SITE = "https://www.gov.br/car/pt-br"
CENTRAL = "https://car.gov.br/#/central/acesso"
CONTACTS = "https://car.gov.br/#/contatos"

#: A gap between declared and drawn area worth a look: above 2% and above a tenth of a hectare.
#: ``zones.AreaCheck.flagged`` also asks for 5 ha, which no gap on a small farm ever reaches.
AREA_PCT, AREA_HA = 2.0, 0.1
#: Smaller overlaps are lines that touch.
OVERLAP_HA = 0.01
#: Below this share of the property an overlap may be no more than two drawings of one border.
OVERLAP_SMALL_PCT = 1.0
SMALL_FARM_MODULES = 4.0

#: What a point asks for. Words, never colours of approval.
LOOK, INFO, SAME, WAIT, UNKNOWN = "look", "info", "same", "wait", "unknown"

_STATUS = {
    "pt": {"AT": "Ativo", "PE": "Pendente", "SU": "Suspenso", "CA": "Cancelado"},
    "en": {"AT": "Ativo (active)", "PE": "Pendente (pending)", "SU": "Suspenso (suspended)",
           "CA": "Cancelado (cancelled)"},
}

_T: Dict[str, Dict[str, str]] = {
    "pt": {
        "tag_look": "Vale conferir", "tag_info": "Para saber", "tag_same": "Sem diferença",
        "tag_wait": "Consultando", "tag_unknown": "Não deu para ver",
        "area": "Tamanho da terra",
        "area_same": "O cadastro declara {a} ha. O desenho no mapa tem {b} ha. É quase igual.",
        "area_more": "O cadastro declara {a} ha. O desenho no mapa tem {b} ha: {d} ha a mais.",
        "area_less": "O cadastro declara {a} ha. O desenho no mapa tem {b} ha: {d} ha a menos.",
        "area_do": "Veja qual número combina com o documento da terra.",
        "area_local": "Pelo método do Incra, o desenho tem {c} ha. Se a terra tem certificação do Incra, esse número "
                      "pode ser o mais próximo da matrícula.",
        "overlap": "Vizinhos por cima do desenho",
        "overlap_none": "Nenhum outro cadastro passa por cima deste desenho.",
        "overlap_one": "Outro cadastro passa por cima deste desenho. Ele cobre {ha} ha, ou {pct}% da área.",
        "overlap_many": "{n} outros cadastros passam por cima deste desenho. O maior cobre {ha} ha, ou {pct}% da área.",
        "overlap_do": "Veja se a divisa está no lugar certo. Se está, guarde os documentos da terra: o órgão "
                      "ambiental pode pedir. Mudar o desenho só para fugir do vizinho não resolve.",
        "overlap_small": "É um pedaço pequeno. Pode ser só diferença entre dois desenhos da mesma divisa.",
        "overlap_wait": "Estamos perguntando ao serviço público do CAR.",
        "overlap_unknown": "O serviço público do CAR não respondeu. Tente de novo mais tarde.",
        "status": "Situação do cadastro",
        "status_is": "No CAR, a situação é «{v}».",
        "status_AT": "Ativo não quer dizer que a análise acabou.",
        "status_PE": "Há algo para resolver com o órgão ambiental. Veja o aviso e o prazo na Central do "
                     "Proprietário/Possuidor, na aba Mensagens.",
        "status_SU": "Com o cadastro suspenso, não dá para enviar a correção pela internet. Fale com o órgão "
                     "ambiental do estado.",
        "status_CA": "Fale com o órgão ambiental do estado para saber o motivo e o que fazer.",
        "stage": "Etapa da análise",
        "stage_is": "O CAR diz: «{v}».",
        "stage_none": "O CAR não informa a etapa.",
        "stage_do": "Enquanto o órgão analisa, só dá para corrigir o cadastro se ele pedir.",
        "updated": "Última mudança no cadastro",
        "updated_on": "O cadastro foi feito em {a} e mudou pela última vez em {b}.",
        "updated_never": "O cadastro foi feito em {a}. O CAR não informa nenhuma mudança depois disso.",
        "updated_do": "Se a terra foi comprada, vendida ou dividida depois, o cadastro precisa ser atualizado.",
        "modules": "Tamanho em módulos fiscais",
        "modules_small": "A terra tem {v} {w}. Até 4 módulos, a lei tem regras mais simples para quem "
                         "trabalha na terra. Pergunte ao órgão ambiental quais valem aqui.",
        "modules_big": "A terra tem {v} {w}, mais do que os 4 das regras mais simples.",
        "title": "O que conferir no cadastro",
        "intro": "Pontos lidos no cadastro público deste imóvel, para olhar com calma.",
        "how": "Como corrigir",
        "how_1": "Entre na Central do Proprietário/Possuidor com a conta gov.br. Na aba Mensagens estão os avisos do "
                 "órgão ambiental, com o prazo.",
        "how_2": "Para corrigir, abra gov.br/car e toque em «Retifique seu CAR». Escolha o estado. Se ele tem sistema "
                 "próprio, o site leva até lá.",
        "how_3": "Ficou com dúvida? Fale com o órgão ambiental do estado, o sindicato ou um técnico de confiança.",
        "unseen": "Esta página não vê as beiras de rio e outras áreas de proteção, a Reserva Legal, os embargos nem os "
                  "avisos enviados. Ela também não corrige o cadastro. Quem decide é o órgão ambiental.",
        "link_central": "Abrir a Central", "link_car": "Abrir gov.br/car", "link_contacts": "Contato do órgão do estado",
        "new_tab": "abre em outra aba",
        "sheet": "Baixar a folha para imprimir", "sheet_wait": "Fazendo a folha. Leva alguns segundos…",
        "sheet_failed": "Não foi possível fazer a folha. Tente de novo.",
        "sheet_note": "Uma página em PDF, com o mapa, e outra com a terra em 2008 quando há imagem. Funciona sem internet depois de baixada. Ela mostra o código e o "
                      "lugar do imóvel: pense em para quem vai mandar.",
        "retry": "Perguntar de novo",
        "property": "Imóvel rural em {place}", "code": "Código do CAR",
        "map_home": "Desenho do cadastro", "map_overlap": "Parte coberta por outro cadastro",
        "map_credit": "Fundo: contém dados Copernicus Sentinel modificados ({y}).",
        "map_credit_landsat": "Fundo: Landsat, USGS/NASA ({y}).",
        "map_none": "Sem imagem de fundo: o serviço de imagens não respondeu.",
        "qr": "Aponte a câmera do celular para abrir este imóvel no Camposcope.",
        "made": "Dados do CAR consultados em {q}. Folha feita em {d}.",
        "file": "folha-do-cadastro",
        "y2008": "A terra em 2008",
        "y2008_why": "O Código Florestal, de 2012, usa o dia 22 de julho de 2008 como data de corte. Há imagens de "
                     "satélite detalhadas de perto dessa data para boa parte do país.",
        "y2008_show": "Ver a imagem de 2008", "y2008_back": "Voltar ao mapa de hoje", "y2008_wait": "Buscando a imagem…",
        "y2008_day": "Sobre este imóvel, a imagem é de {a}.",
        "y2008_days": "Sobre este imóvel, as imagens são de {a} a {b}.",
        "y2008_before": "É tudo de antes da data de corte.",
        "y2008_after": "Atenção: é tudo de depois da data de corte.",
        "y2008_mixed": "Atenção: {p}% é de antes da data de corte. O resto é de depois.",
        "y2008_part": "A imagem cobre {c}% do imóvel.",
        "y2008_none": "Não há imagem deste conjunto sobre este imóvel.",
        "y2008_failed": "Não foi possível buscar a imagem de 2008. Tente de novo mais tarde.",
        "y2008_limit": "A imagem ajuda a lembrar como era a terra. Ela não diz se uma área pode ser usada ou precisa "
                       "ser recuperada. Quem decide é o órgão ambiental.",
        "y2008_then": "Perto de 2008", "y2008_now": "Imagem recente",
        "y2008_credit": "Imagem: Google LLC, Brazil Forest Imagery Dataset 2008, feito com imagens SPOT (CNES).",
    },
    "en": {
        "tag_look": "Worth checking", "tag_info": "Good to know", "tag_same": "No difference",
        "tag_wait": "Asking", "tag_unknown": "Could not see",
        "area": "Size of the land",
        "area_same": "The record declares {a} ha. The outline on the map has {b} ha. Almost the same.",
        "area_more": "The record declares {a} ha. The outline on the map has {b} ha: {d} ha more.",
        "area_less": "The record declares {a} ha. The outline on the map has {b} ha: {d} ha less.",
        "area_do": "See which number matches the land document.",
        "area_local": "By the method of Incra, the land agency, the outline has {c} ha. If Incra certified the land, "
                      "this number may be the closest to the land title.",
        "overlap": "Neighbours over the outline",
        "overlap_none": "No other record covers this outline.",
        "overlap_one": "Another record covers part of this outline: {ha} ha, or {pct}% of the area.",
        "overlap_many": "{n} other records cover part of this outline. The largest covers {ha} ha, or {pct}% of the area.",
        "overlap_do": "See whether the border is in the right place. If it is, keep the land documents: the "
                      "environmental agency may ask for them. Redrawing only to avoid the neighbour does not help.",
        "overlap_small": "It is a small piece. It may be only two drawings of the same border.",
        "overlap_wait": "We are asking the public CAR service.",
        "overlap_unknown": "The public CAR service did not answer. Try again later.",
        "status": "Status of the record",
        "status_is": "In the CAR, the status is «{v}».",
        "status_AT": "Active does not mean that the analysis is over.",
        "status_PE": "Something has to be settled with the environmental agency. See the notice and the deadline in the "
                     "owner's page (Central do Proprietário/Possuidor), under Mensagens.",
        "status_SU": "A suspended record cannot be corrected online. Talk to the state environmental agency.",
        "status_CA": "Ask the state environmental agency for the reason and what to do.",
        "stage": "Stage of the analysis",
        "stage_is": "The CAR says: «{v}».",
        "stage_none": "The CAR does not give the stage.",
        "stage_do": "While the agency is analysing, the record can be corrected only if the agency asks.",
        "updated": "Last change to the record",
        "updated_on": "The record was made on {a} and last changed on {b}.",
        "updated_never": "The record was made on {a}. The CAR gives no change after that.",
        "updated_do": "If the land was bought, sold or divided since then, the record has to be updated.",
        "modules": "Size in fiscal modules",
        "modules_small": "The land has {v} fiscal modules. Up to 4, the law has simpler rules for those who work the "
                         "land. Ask the environmental agency which ones apply here.",
        "modules_big": "The land has {v} fiscal modules, more than the 4 of the simpler rules.",
        "title": "What to check in the record",
        "intro": "Points read from the public record of this property, to look at calmly.",
        "how": "How to correct it",
        "how_1": "Sign in to the owner's page (Central do Proprietário/Possuidor) with a gov.br account. The agency's "
                 "notices, with their deadline, are under Mensagens.",
        "how_2": "To correct, open gov.br/car and choose «Retifique seu CAR». Pick the state. If it has its own "
                 "system, the site takes you there.",
        "how_3": "In doubt? Talk to the state environmental agency, the union or a technician you trust.",
        "unseen": "This page cannot see riversides and other protected strips, the Legal Reserve, embargoes or the notices "
                  "sent. It does not correct the record either. The environmental agency decides.",
        "link_central": "Open the owner's page", "link_car": "Open gov.br/car", "link_contacts": "State agency contacts",
        "new_tab": "opens in another tab",
        "sheet": "Download the sheet to print", "sheet_wait": "Making the sheet. It takes a few seconds…",
        "sheet_failed": "The sheet could not be made. Try again.",
        "sheet_note": "One PDF page, with the map, and another with the land in 2008 where there is an image. It works offline once downloaded. It shows the code and the place of "
                      "the property: think about who you send it to.",
        "retry": "Ask again",
        "property": "Rural property in {place}", "code": "CAR code",
        "map_home": "Outline in the record", "map_overlap": "Part covered by another record",
        "map_credit": "Background: contains modified Copernicus Sentinel data ({y}).",
        "map_credit_landsat": "Background: Landsat, USGS/NASA ({y}).",
        "map_none": "No background image: the image service did not answer.",
        "qr": "Point a phone camera here to open this property in Camposcope.",
        "made": "CAR data read on {q}. Sheet made on {d}.",
        "file": "record-sheet",
        "y2008": "The land in 2008",
        "y2008_why": "The Forest Code, a law of 2012, uses 22 July 2008 as its cut-off date. For much of the country "
                     "there are detailed satellite images from close to that date.",
        "y2008_show": "See the 2008 image", "y2008_back": "Back to today's map", "y2008_wait": "Looking for the image…",
        "y2008_day": "Over this property, the image is from {a}.",
        "y2008_days": "Over this property, the images are from {a} to {b}.",
        "y2008_before": "All of it is from before the cut-off date.",
        "y2008_after": "Take care: all of it is from after the cut-off date.",
        "y2008_mixed": "Take care: {p}% is from before the cut-off date. The rest is from after.",
        "y2008_part": "The image covers {c}% of the property.",
        "y2008_none": "This set has no image over this property.",
        "y2008_failed": "The 2008 image could not be fetched. Try again later.",
        "y2008_limit": "The image helps to recall how the land was. It does not say whether an area may be used or has "
                       "to be restored. The environmental agency decides.",
        "y2008_then": "Around 2008", "y2008_now": "Recent image",
        "y2008_credit": "Image: Google LLC, Brazil Forest Imagery Dataset 2008, made from SPOT images (CNES).",
    },
}

HOW = (("how_1", "link_central", CENTRAL), ("how_2", "link_car", CAR_SITE), ("how_3", "link_contacts", CONTACTS))


def words(lang: str) -> Dict[str, str]:
    return _T["en" if lang == "en" else "pt"]


def _ha(value: float, lang: str) -> str:
    """Two decimals below 100 ha, where a farmer counts them; one above."""
    return fmt_num(value, 2 if abs(value) < 100 else 1, lang)


def area_differs(declared: float, computed: float) -> bool:
    gap = abs(computed - declared)
    return declared > 0 and gap > AREA_HA and 100.0 * gap / declared > AREA_PCT


def real_overlaps(overlaps: Sequence[Mapping[str, Any]]) -> List[Mapping[str, Any]]:
    """Without the neighbours that only touch, the largest first."""
    return sorted((o for o in overlaps if float(o["overlap_ha"]) >= OVERLAP_HA),
                  key=lambda o: -float(o["overlap_ha"]))


def land_2008(summary: Mapping[str, Any], lang: str) -> str:
    """When the 2008 images over this property were taken, in words (``services/spot.py`` measures it).

    The mosaic is of *about* 2008 and in places it is later than the law's date, so the picture never
    goes without this. Dates of photographs only, nothing about the land (doc/12 §4).
    """
    t = words(lang)
    if not summary.get("has_coverage"):
        return t["y2008_none"]
    first, last, cut = summary["date_min"], summary["date_max"], summary["cutoff"]
    out = [t["y2008_day"].format(a=fmt_date(first, lang)) if first == last
           else t["y2008_days"].format(a=fmt_date(first, lang), b=fmt_date(last, lang))]
    before = summary.get("pre_cutoff_pct")
    if last < cut:
        out.append(t["y2008_before"])
    elif first >= cut:
        out.append(t["y2008_after"])
    elif before is not None:
        out.append(t["y2008_mixed"].format(p=fmt_num(min(max(before, 1), 99), 0, lang)))
    covered = summary.get("covered_pct")
    if covered is not None and covered < 99.5:
        out.append(t["y2008_part"].format(c=fmt_num(max(covered, 1), 0, lang)))
    return " ".join(out)


def checklist(imovel: Mapping[str, Any], *, declared_ha: float, computed_ha: float, local_ha: float = 0.0,
              overlaps: Sequence[Mapping[str, Any]], overlaps_checked: bool, overlaps_error: str,
              lang: str = "pt") -> List[Dict[str, str]]:
    """The points, those worth a look first. ``key state tag title text action``, all strings.

    Empty for anything that is not a CAR record: the 500 ha square has nothing to correct."""
    if not imovel or imovel.get("kind") != "imovel":
        return []
    L = "en" if lang == "en" else "pt"
    t = _T[L]
    out: List[Dict[str, str]] = []

    def add(key: str, state: str, text: str, action: str = "") -> None:
        out.append({"key": key, "state": state, "tag": t[f"tag_{state}"], "title": t[key], "text": text,
                    "action": action})

    # status
    code = str(imovel.get("status_imovel") or "").strip()
    name = _STATUS[L].get(code, code)
    if name:
        add("status", LOOK if code in ("PE", "SU", "CA") else INFO, t["status_is"].format(v=name),
            t.get(f"status_{code}", ""))

    # overlaps
    if overlaps_checked:
        found = real_overlaps(overlaps)
        if not found:
            add("overlap", SAME, t["overlap_none"])
        else:
            top = found[0]
            pct = float(top["overlap_pct_do_imovel"])
            text = t["overlap_one" if len(found) == 1 else "overlap_many"].format(
                n=len(found), ha=_ha(float(top["overlap_ha"]), L), pct=fmt_num(pct, 0 if pct >= 10 else 1, L)
                if pct >= 0.1 else ("menos de 0,1" if L == "pt" else "less than 0.1"))
            add("overlap", LOOK, text, t["overlap_small" if pct < OVERLAP_SMALL_PCT else "overlap_do"])
    elif overlaps_error:
        add("overlap", UNKNOWN, t["overlap_unknown"])
    else:
        add("overlap", WAIT, t["overlap_wait"])

    # declared against drawn
    a, b = float(declared_ha or 0), float(computed_ha or 0)
    if a > 0 and b > 0:
        # One precision for the three numbers, so that the difference is theirs.
        places = 2 if max(a, b) < 100 else 1
        sa, sb = round(a, places), round(b, places)
        kw = dict(a=fmt_num(sa, places, L), b=fmt_num(sb, places, L), d=fmt_num(abs(sb - sa), places, L))
        local = t["area_local"].format(c=fmt_num(local_ha, places, L)) if local_ha else ""
        if area_differs(a, b):
            add("area", LOOK, t["area_more" if b > a else "area_less"].format(**kw),
                " ".join(filter(None, (t["area_do"], local))))
        else:
            add("area", SAME, t["area_same"].format(**kw), local)

    # the stage, quoted
    stage = str(imovel.get("condicao") or "").strip()
    add("stage", INFO, t["stage_is"].format(v=stage) if stage else t["stage_none"], t["stage_do"])

    # dates
    made, changed = imovel.get("dat_criacao"), imovel.get("data_atualizacao")
    if made:
        text = (t["updated_on"].format(a=fmt_date(made, L), b=fmt_date(changed, L)) if changed
                else t["updated_never"].format(a=fmt_date(made, L)))
        add("updated", INFO, text, t["updated_do"])

    # fiscal modules
    modules = float(imovel.get("m_fiscal") or 0)
    if modules > 0:
        key = "modules_small" if modules <= SMALL_FARM_MODULES else "modules_big"
        add("modules", INFO, t[key].format(v=fmt_num(modules, 2 if modules < 10 else 0, L),
                                       w="módulo fiscal" if modules < 2 else "módulos fiscais"))

    order = {LOOK: 0, WAIT: 1, UNKNOWN: 1, SAME: 2, INFO: 3}
    return sorted(out, key=lambda r: order[r["state"]])
