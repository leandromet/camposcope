"""What the land-cover result says before its chart: a sentence, a difference, then-and-now.

Plain rules over rows already on screen, for both pages; nothing here asks Earth Engine. Quantities
only: no cause, no judgement of whoever owns the land, nothing about legality (constraint C4).
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Sequence

from ..config.cover_groups import Scheme
from ..report_kit.text import fmt_ha, fmt_num, fmt_pct, fmt_signed

#: A peak or a low is named when it passes both ends of the series by this many points.
TURN_POINTS = 5.0
#: A year with more than this share unseen (cloud, mostly) is not an end, a peak or a low.
MAX_UNSEEN_PCT = 5.0
#: The then-and-now chart leaves out groups below this share at both ends; the table has them all.
CHART_MIN_PCT = 1.0

Shares = Dict[int, Dict[int, float]]            # year -> group -> % of the zone

_T = {
    "pt": {
        "in_property": "no imóvel", "in_parcel": "no lote", "in_area": "na área",
        "in_ring": "no entorno de {label}",
        "same": "{main} era a principal cobertura {where} em {ya} ({pa}) e em {yb} ({pb}).",
        "moved": "Em {ya}, a principal cobertura {where} era {a} ({pa}); em {yb}, {b} ({pb}).",
        "one": "Em {ya}, a principal cobertura {where} era {a} ({pa}).",
        "peak": " {main} chegou a {p} em {y}, o ponto mais alto.",
        "low": " {main} ficou em {p} em {y}, o ponto mais baixo.",
        "diff": "{main} em {y}: {p} {where}, {r} no entorno de {km} km.",
        "before": "Em {y}, a diferença era de {d} pontos.",
        "points": "pontos percentuais",
    },
    "en": {
        "in_property": "on the property", "in_parcel": "on the parcel", "in_area": "in the area",
        "in_ring": "in the {label} ring",
        "same": "{main} was the main cover {where} in {ya} ({pa}) and in {yb} ({pb}).",
        "moved": "In {ya}, the main cover {where} was {a} ({pa}); in {yb}, {b} ({pb}).",
        "one": "In {ya}, the main cover {where} was {a} ({pa}).",
        "peak": " {main} reached {p} in {y}, its highest point.",
        "low": " {main} was at {p} in {y}, its lowest point.",
        "diff": "{main} in {y}: {p} {where}, {r} within {km} km around it.",
        "before": "In {y}, the difference was {d} points.",
        "points": "percentage points",
    },
}


def _lang(lang: str) -> str:
    return lang if lang in _T else "pt"


def shares(group_rows: Sequence[Dict[str, Any]], zones: Sequence[str]) -> Shares:
    """Each group's share per year, over the zones given taken as one area."""
    wanted, area = set(zones), {}
    for r in group_rows:
        if r["zone_key"] in wanted:
            year = area.setdefault(int(r["year"]), {})
            year[r["class_id"]] = year.get(r["class_id"], 0.0) + float(r["area_ha"])
    out: Shares = {}
    for year in sorted(area):
        total = sum(area[year].values())
        if total > 0:
            out[year] = {g: 100.0 * ha / total for g, ha in area[year].items()}
    return out


def clear_years(share: Shares, scheme: Scheme) -> List[int]:
    return [y for y, s in share.items() if s.get(scheme.no_data, 0.0) <= MAX_UNSEEN_PCT]


def _name(scheme: Scheme, group: int, lang: str) -> str:
    return scheme.row(group)[f"class_{lang}"]


def _inside(label: str) -> str:
    """A label in the middle of a sentence."""
    return label[:1].lower() + label[1:]


def _main(share: Dict[int, float], scheme: Scheme) -> int:
    return max((g for g in share if g != scheme.no_data), key=lambda g: (share[g], -g))


def _where(zone: Dict[str, Any], kind: str, lang: str) -> str:
    if zone.get("zone_kind") == "ring":
        return _T[lang]["in_ring"].format(label=zone.get("zone_label", ""))
    return _T[lang][{"imovel": "in_property", "parcel": "in_parcel"}.get(kind, "in_area")]


def opening(share: Shares, zone: Dict[str, Any], kind: str, scheme: Scheme, lang: str) -> str:
    """The main cover at both ends, and the turn in between that the ends would hide."""
    lang = _lang(lang)
    t, years = _T[lang], clear_years(share, scheme)
    if not years:
        return ""
    ya, yb = years[0], years[-1]
    a, b = _main(share[ya], scheme), _main(share[yb], scheme)
    words = dict(where=_where(zone, kind, lang), ya=ya, yb=yb, main=_name(scheme, a, lang),
                 a=_inside(_name(scheme, a, lang)), b=_inside(_name(scheme, b, lang)),
                 pa=fmt_pct(share[ya][a], 0, lang), pb=fmt_pct(share[yb][b], 0, lang))
    text = t["one" if ya == yb else "same" if a == b else "moved"].format(**words)
    for group in dict.fromkeys((a, b)):
        line = {y: share[y].get(group, 0.0) for y in years}
        for key, year, past in (
                ("peak", max(years, key=lambda y: line[y]), lambda y: line[y] - max(line[ya], line[yb])),
                ("low", min(years, key=lambda y: line[y]), lambda y: min(line[ya], line[yb]) - line[y])):
            if past(year) >= TURN_POINTS:
                text += t[key].format(main=_name(scheme, group, lang), y=year,
                                      p=fmt_pct(line[year], 0, lang))
    return text


def difference(inside: Shares, around: Shares, radius_m: Optional[int], kind: str, scheme: Scheme,
               lang: str) -> Dict[str, str]:
    """The property's main cover today against the same cover in all the rings together, in
    percentage points. Rounded first, subtracted after, so the three numbers agree on screen."""
    lang = _lang(lang)
    t = _T[lang]
    years = [y for y in clear_years(inside, scheme) if y in clear_years(around, scheme)]
    if not years or not radius_m:
        return {}
    group = _main(inside[years[-1]], scheme)

    def at(year: int):
        p, r = (round(s[year].get(group, 0.0), 1) for s in (inside, around))
        return p, r, round(p - r, 1)

    p, r, d = at(years[-1])
    out = {"number": fmt_signed(d, 1, lang), "unit": t["points"], "before": "",
           "text": t["diff"].format(main=_name(scheme, group, lang), y=years[-1],
                                    p=fmt_pct(p, 1, lang), r=fmt_pct(r, 1, lang),
                                    where=_where({}, kind, lang),
                                    km=fmt_num(radius_m / 1000, 0 if radius_m % 1000 == 0 else 1, lang))}
    if len(years) > 1:
        out["before"] = t["before"].format(y=years[0], d=fmt_signed(at(years[0])[2], 1, lang))
    return out


def then_and_now(share: Shares, area_ha: Dict[int, float], scheme: Scheme, lang: str) -> List[Dict[str, Any]]:
    """One row per group present at either end, in the order of the stack. ``area_ha`` is the zone's
    area per year, so that the table can give hectares too."""
    lang = _lang(lang)
    years = clear_years(share, scheme)
    if len(years) < 2:
        return []
    ya, yb = years[0], years[-1]
    rows = []
    for group in range(len(scheme.order)):
        a, b = share[ya].get(group, 0.0), share[yb].get(group, 0.0)
        if a <= 0 and b <= 0:
            continue
        ra, rb = round(a, 1), round(b, 1)
        rows.append({
            "label": _name(scheme, group, lang), "color": scheme.row(group)["color"],
            "year_a": ya, "year_b": yb, "pct_a": a, "pct_b": b,
            "in_chart": max(a, b) >= CHART_MIN_PCT,
            "text_a": fmt_pct(ra, 1, lang), "text_b": fmt_pct(rb, 1, lang),
            "ha_a": fmt_ha(a * area_ha[ya] / 100, 1, lang), "ha_b": fmt_ha(b * area_ha[yb] / 100, 1, lang),
            "change": fmt_signed(round(rb - ra, 1), 1, lang),
        })
    return rows


def zone_area(rows: Sequence[Dict[str, Any]], zone_key: str) -> Dict[int, float]:
    out: Dict[int, float] = {}
    for r in rows:
        if r["zone_key"] == zone_key:
            out[int(r["year"])] = out.get(int(r["year"]), 0.0) + float(r["area_ha"])
    return out


def result(history_rows: Sequence[Dict[str, Any]], zones: Sequence[Dict[str, Any]], active: str,
           kind: str, scheme: Scheme, lang: str) -> Dict[str, Any]:
    """Everything the top of the tab shows, for the zone chosen."""
    empty = {"sentence": "", "difference": {}, "then_now": []}
    zone = next((z for z in zones if z["zone_key"] == active), None)
    if not history_rows or zone is None:
        return empty
    groups = scheme.rows(list(history_rows))
    rings = [z for z in zones if z["zone_kind"] == "ring"]
    home = next(z for z in zones if z["zone_kind"] != "ring")
    share = shares(groups, [active])
    return {
        "sentence": opening(share, zone, kind, scheme, lang),
        "difference": difference(
            shares(groups, [home["zone_key"]]), shares(groups, [z["zone_key"] for z in rings]),
            max((z.get("radius_m") or 0 for z in rings), default=0), kind, scheme, lang),
        "then_now": then_and_now(share, zone_area(groups, active), scheme, lang),
    }
