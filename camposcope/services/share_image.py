"""The share image and the map image of a result: Camposcope's side of ``report_kit.share``.

One PNG that explains itself in a message: what the place is, the sentence that opens the
land-cover result, the main groups then and now, a map, sources and the address of the app.
Nothing is computed again: sentence and numbers are ``cover_summary``'s, for the property itself.

**An image travels further than a link**, so by default it identifies no property: no code, no
holder, no coordinates, no area in hectares, no outline, and the address is the app's front page.
:func:`anonymous` builds such a request from the few values it may carry, so nothing else can reach
the drawing. Its map is the region: 15 km wide, in cells of 150 m, framed on a 5 km grid, so
its middle says nothing about where the property is. It is protection against a glance, not against
somebody who compares the pattern with a land-cover map.

:func:`identified` is the reader's own choice, off by default: code, exact link and outline.
"""

from __future__ import annotations

import io
import logging
import math
import re
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Callable, Dict, List, Mapping, Optional, Sequence, Tuple

from .. import report_kit as rk
from ..components.place_link import _text as link_value
from ..config.citation import APP_URL
from ..config.cover_groups import COLORS, Scheme
from ..report_kit import maps as kmaps
from ..report_kit import share
from ..report_kit.text import fmt_date, fmt_pct
from . import cover_summary

logger = logging.getLogger(__name__)

BRAND = "UmaTerra · Camposcope"
KINDS = ("phone", "link", "map")
OTHER_COLOR = "#e6e6e6"

REGION_M, GRID_M, CELL_M = 15_000, 5_000, 150
THUMB_TIMEOUT_S = 45.0
#: Groups named on the image, the largest at either end; the rest is one pale colour.
MAX_GROUPS = {"phone": 3, "link": 3}

_T = {
    "pt": {
        "rural": "Imóvel rural", "square": "Área escolhida", "park": "Área protegida",
        "code": "Código {code}", "other": "Outras coberturas",
        "source": "Fonte: {source}, {ya} e {yb}.",
        "region_label": "A região em {y}",
        "region_note": "O mapa mostra a região e não marca o lugar analisado.",
        "home_label": "Mapa de {y}",
        "s2": "Fundo: contém dados Copernicus Sentinel modificados ({y}).",
        "landsat": "Fundo: Landsat, USGS/NASA ({y}).",
        "region_title": "Cobertura da terra na região em {y}",
        "home_title": "Cobertura da terra no imóvel em {y}",
        "map_source": "Fonte: {source}, {y}, em grupos simples.",
        "home_note": "As porcentagens são da área dentro da linha branca.",
        "map_date": "Imagem feita em {date}. {link}",
        "outline": "Limite do imóvel", "file": "imagem", "file_map": "mapa",
    },
    "en": {
        "rural": "Rural property", "square": "Selected area", "park": "Protected area",
        "code": "Code {code}", "other": "Other cover",
        "source": "Source: {source}, {ya} and {yb}.",
        "region_label": "The region in {y}",
        "region_note": "The map shows the region and does not mark the place analysed.",
        "home_label": "Map of {y}",
        "s2": "Background: contains modified Copernicus Sentinel data ({y}).",
        "landsat": "Background: Landsat, USGS/NASA ({y}).",
        "region_title": "Land cover in the region in {y}",
        "home_title": "Land cover on the property in {y}",
        "map_source": "Source: {source}, {y}, in simple groups.",
        "home_note": "Percentages are of the area inside the white line.",
        "map_date": "Image made on {date}. {link}",
        "outline": "Property boundary", "file": "image", "file_map": "map",
    },
}


class ShareImageError(RuntimeError):
    """There is nothing to draw yet."""


@dataclass(frozen=True)
class Page:
    """What differs between Brazil and Canada."""

    scheme: Scheme
    codes: Tuple[int, ...]                      # every official class code
    image: Callable[[int], Any]                 # year -> ee.Image of class codes
    source: Mapping[str, str]
    boundary: Mapping[str, str]                 # who drew the outline, for the identified image
    accent: str


@dataclass(frozen=True)
class ShareRequest:
    """Everything one image is made from. ``code``, ``outline`` and an exact ``link`` are only ever
    set by :func:`identified`."""

    kind: str                                   # "rural" | "square" | "park"
    where: str
    lang: str
    sentence: str
    then_now: Tuple[Dict[str, Any], ...]
    region: Tuple[float, float]                 # a point of a 5 km grid, never the property's own
    link: str = APP_URL
    code: str = ""
    outline: Optional[Dict[str, Any]] = None


def _lang(lang: str) -> str:
    return "pt" if lang == "pt" else "en"


def region_of(lat: float, lon: float) -> Tuple[float, float]:
    """The point of the 5 km grid nearest to a place, as ``(lat, lon)`` with two decimals."""
    step = GRID_M / 111_320
    glat = round(lat / step) * step
    wide = step / max(0.05, math.cos(math.radians(glat)))
    return round(glat, 2), round(round(lon / wide) * wide, 2)


def anonymous(page: Page, *, kind: str, where: str, lat: float, lon: float, lang: str,
              history_rows: Sequence[Dict[str, Any]], zones: Sequence[Dict[str, Any]],
              cover_kind: str) -> ShareRequest:
    """The default: only the region, the words and the shares."""
    L = _lang(lang)
    home = next((z["zone_key"] for z in zones if z["zone_kind"] != "ring"), "")
    said = cover_summary.result(history_rows, zones, home, cover_kind, page.scheme, L)
    if not said["then_now"]:
        raise ShareImageError("no land cover yet")
    # "98%", not "98 %": the kit breaks a line at any space.
    tight = lambda v: v.replace(" %", "%") if isinstance(v, str) else v               # noqa: E731
    keep = ("label", "color", "year_a", "year_b", "pct_a", "pct_b", "text_a", "text_b")
    return ShareRequest(kind=kind, where=where, lang=L, sentence=tight(said["sentence"]),
                        then_now=tuple({k: tight(r[k]) for k in keep} for r in said["then_now"]),
                        region=region_of(lat, lon))


def identified(req: ShareRequest, *, code: str, address: Mapping[str, Any], path: str,
               outline: Dict[str, Any]) -> ShareRequest:
    """With the code, the outline and the link the page's own "Copy link" gives."""
    from dataclasses import replace
    query = "&".join(f"{k}={link_value(k, v)}" for k, v in address.items() if v not in (None, ""))
    return replace(req, code=code, outline=outline, link=f"{APP_URL}{path}?{query}")


# --------------------------------------------------------------------------- #
# What it says
# --------------------------------------------------------------------------- #
def shown(req: ShareRequest, limit: int) -> List[Dict[str, Any]]:
    """The largest groups at either end, largest first, from 1% up."""
    rows = [r for r in req.then_now if max(r["pct_a"], r["pct_b"]) >= cover_summary.CHART_MIN_PCT
            and r["color"] != COLORS["no_data"]]
    return sorted(rows, key=lambda r: -max(r["pct_a"], r["pct_b"]))[:limit]


def build_card(page: Page, req: ShareRequest, shape: str) -> share.ShareCard:
    t, L = _T[req.lang], req.lang
    rows = shown(req, MAX_GROUPS[shape])
    ya, yb = req.then_now[0]["year_a"], req.then_now[0]["year_b"]
    # Rounded first, subtracted after, so the column adds up to 100 as printed.
    rest = [max(0.0, 100.0 - sum(round(r[f"pct_{end}"], 1) for r in rows)) for end in "ab"]
    other = (share.ThenNow(t["other"], rest[0], rest[1], fmt_pct(rest[0], 1, L).replace(" %", "%"),
                           fmt_pct(rest[1], 1, L).replace(" %", "%"),
                           OTHER_COLOR) if max(rest) >= 0.05 else None)
    source = t["source"].format(source=page.source[L], ya=ya, yb=yb)
    source += " " + (page.boundary[L] if req.outline else t["region_note"])
    return share.ShareCard(
        title=t[req.kind], sentence=req.sentence, source=source, link=req.link, brand=BRAND,
        context=" · ".join(p for p in (t["code"].format(code=req.code) if req.code else "", req.where) if p),
        then_label=str(ya), now_label=str(yb),
        numbers=[share.ThenNow(r["label"], r["pct_a"], r["pct_b"], r["text_a"], r["text_b"], r["color"])
                 for r in rows],
        other=other, map_label=t["home_label" if req.outline else "region_label"].format(y=yb),
        accent=page.accent, lang=L)


def filename(req: ShareRequest, kind: str, when: Optional[datetime] = None) -> str:
    t = _T[req.lang]
    parts = ["camposcope"]
    if req.code:
        parts.append(re.sub(r"[^A-Za-z0-9-]+", "-", req.code))
    parts.append(t["file_map"] if kind == "map" else t["file"])
    if kind != "map":
        parts.append("{}x{}".format(*share.SHAPES[kind]))
    parts.append((when or datetime.now(timezone.utc)).strftime("%Y%m%d-%H%M"))
    return "_".join(parts) + ".png"


# --------------------------------------------------------------------------- #
# The map
# --------------------------------------------------------------------------- #
def region_view(req: ShareRequest, w: int, h: int) -> kmaps.MapView:
    lat, lon = req.region
    x, y = kmaps.to_merc(lon, lat)
    half = REGION_M / math.cos(math.radians(lat)) / 2
    return kmaps.MapView(x - half, y - half * h / w, x + half, y + half * h / w, int(w), int(h))


def _cover_image(page: Page, year: int, colors: Sequence[str]):
    """The classes as groups; a group whose colour is not in ``colors`` is pale."""
    index = {k: i for i, k in enumerate(page.scheme.order)}
    palette = [(COLORS[k] if COLORS[k] in colors else OTHER_COLOR).lstrip("#") for k in page.scheme.order]
    codes = list(page.codes)
    image = page.image(year).remap(codes, [index[page.scheme.group_of(c)] for c in codes])
    return image, {"min": 0, "max": len(palette) - 1, "palette": palette}


def _region_map(page: Page, req: ShareRequest, year: int, colors: Sequence[str], w: int, h: int):
    import ee
    from dataclasses import replace
    view = region_view(req, w, h)
    cols = REGION_M // CELL_M
    coarse = replace(view, px_w=cols, px_h=max(1, round(cols * h / w)))
    image, vis = _cover_image(page, year, colors)
    # A half-seen cell would come out half transparent: count the unseen pixels as "no data" first.
    image = image.unmask(page.scheme.no_data, False).reduceResolution(ee.Reducer.mode(), maxPixels=1024)
    image = image.updateMask(image.neq(page.scheme.no_data))
    data = kmaps.fetch_thumbnail(image.visualize(**vis), coarse, "png", timeout=THUMB_TIMEOUT_S,
                                 cache_key=f"share:{page.source['en']}:{year}:{','.join(colors)}")
    return rk.MapComposition(view=view, overlays=[data])


def _home_map(page: Page, req: ShareRequest, year: int, colors: Sequence[str], w: int, h: int,
              label: Optional[str]):
    view = share.view_for([req.outline], w, h, label=label, lang=req.lang)
    back_year = max(int(year), 2019)            # the first full year of Sentinel-2 surface data

    def imagery():
        picked = kmaps.imagery_backdrop(view, back_year, fill=True)
        return kmaps.fetch_thumbnail(picked[0], view, "jpg", timeout=THUMB_TIMEOUT_S,
                                     cache_key=f"backdrop-filled:{back_year}") if picked else None

    image, vis = _cover_image(page, year, colors)
    image = image.updateMask(image.neq(page.scheme.no_data))
    with ThreadPoolExecutor(max_workers=2) as pool:
        back = pool.submit(imagery)
        front = pool.submit(kmaps.fetch_thumbnail, image.visualize(**vis), view, "png",
                            cache_key=f"share:{page.source['en']}:{year}:{','.join(colors)}",
                            timeout=THUMB_TIMEOUT_S)
        layer = front.result()
        try:
            backdrop = back.result()
        except Exception as exc:                       # noqa: BLE001
            logger.warning("Share image: no background image: %s", exc)
            backdrop = None
    return rk.MapComposition(
        view=view, backdrop=backdrop, overlays=[layer], clip_to=req.outline,
        vectors=[rk.VectorLayer(req.outline, stroke="#ffffff", width_pt=1.4)],
        attribution=_credit(view, back_year, req.lang) if backdrop else "")


def _credit(view, year: int, lang: str) -> str:
    small = view.longest_side_km <= kmaps.S2_MAX_KM
    # the holes of Sentinel-2 are closed with the years on either side (report_kit.maps, ``fill``)
    return _T[lang]["s2" if small else "landsat"].format(y=f"{year - 1}–{year + 1}" if small else year)


def share_png(page: Page, req: ShareRequest, shape: str) -> bytes:
    """A map that cannot be fetched is said in its place; the rest stands."""
    from .ee_client import get_ee

    card = build_card(page, req, shape)
    year, colors = int(card.now_label), tuple(n.color for n in card.numbers)
    try:
        get_ee()
        credit = _T[req.lang]["s2"].format(y="2000–2000") if req.outline else ""
        w, h = share.map_box(card, shape, credit)
        card.map = (_home_map(page, req, year, colors, w, h, card.map_label) if req.outline
                    else _region_map(page, req, year, colors, w, h))
        if card.other is None and not req.outline:      # the region has more than the property has
            card.map.legend = [rk.LegendItem(OTHER_COLOR, _T[req.lang]["other"])]
    except Exception as exc:                           # noqa: BLE001
        logger.warning("Share image: no map: %s", type(exc).__name__)
        card.map = None
    return rk.render_share(card, shape)


def colours_in(data: bytes) -> List[str]:
    """The colours of a class picture, the largest first."""
    from PIL import Image
    found = Image.open(io.BytesIO(data)).convert("RGBA").getcolors(maxcolors=1 << 24)
    return ["#%02x%02x%02x" % c[:3] for _, c in sorted(found, reverse=True) if c[3]]


def map_png(page: Page, req: ShareRequest, when: Optional[datetime] = None) -> bytes:
    """The map alone, with every group it shows."""
    from .ee_client import get_ee

    t, L = _T[req.lang], req.lang
    year = req.then_now[0]["year_b"]
    w, h = share.MAP_IMAGE_BOX
    colors = tuple(COLORS[k] for k in page.scheme.order[:-1])
    get_ee()
    if req.outline:
        comp = _home_map(page, req, year, colors, w, h, None)
        comp.legend = [rk.LegendItem(r["color"], f"{r['label']} ({r['text_b']})") for r in
                       sorted(req.then_now, key=lambda r: -r["pct_b"]) if r["pct_b"] > 0]
        comp.legend.append(rk.LegendItem("#ffffff", t["outline"], kind="line"))
        title, note = t["home_title"], f"{t['home_note']} {page.boundary[L]}"
    else:
        comp = _region_map(page, req, year, colors, w, h)
        names = {COLORS[k]: page.scheme.labels[L][k] for k in page.scheme.order}
        comp.legend = [rk.LegendItem(c, names[c]) for c in colours_in(comp.overlays[0]) if c in names]
        title, note = t["region_title"], t["region_note"]
    card = build_card(page, req, "phone")
    return rk.render_map_image(
        comp, title.format(y=year), " · ".join(p for p in (card.title, card.context) if p),
        [f"{t['map_source'].format(source=page.source[L], y=year)} {note}",
         t["map_date"].format(date=fmt_date(when or datetime.now(timezone.utc), L), link=req.link)],
        BRAND, L, accent=page.accent)


def build(page: Page, req: ShareRequest, kind: str) -> Tuple[bytes, str]:
    """``(PNG, file name)`` for one of :data:`KINDS`. Blocking."""
    if kind not in KINDS:
        raise ValueError(f"unknown image {kind!r}")
    data = map_png(page, req) if kind == "map" else share_png(page, req, kind)
    return data, filename(req, kind)


# --------------------------------------------------------------------------- #
# Brazil
# --------------------------------------------------------------------------- #
def _brazil() -> Page:
    from ..config import mapbiomas as mb
    from ..config.cover_groups import MAPBIOMAS_SCHEME
    from .layers import mapbiomas_year_image
    return Page(
        scheme=MAPBIOMAS_SCHEME, codes=tuple(sorted(mb.MAPBIOMAS_LABELS_PT)), image=mapbiomas_year_image,
        source={"pt": "MapBiomas Coleção 11 (CC BY-SA 4.0)", "en": "MapBiomas Collection 11 (CC BY-SA 4.0)"},
        boundary={"pt": "Limite do CAR, autodeclarado; não prova propriedade.",
                  "en": "Boundary from the CAR, self-declared; it does not prove ownership."},
        accent="#2f7d4f")


BRAZIL = _brazil()
