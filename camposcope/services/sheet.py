"""The one-page sheet of a CAR record: to print, to keep on the phone, to take to the technician.

Same words as the card on screen (``services/checklist.py``), a map, boxes to tick and a QR code. It
is about one property and names it, because its reader asked for that property's paper; it never names
the neighbours whose records overlap it. Works without internet once downloaded, and without Earth
Engine: the map then has the outlines on white and says why.
"""

from __future__ import annotations

import io
import logging
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Mapping, Optional

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph

from .. import report_kit as rk
from ..components.place_link import _text as link_value
from ..config.citation import APP_URL
from ..config.mapbiomas import MAPBIOMAS_YEAR_END
from ..config.settings import SPOT_ENABLED
from ..config.sicar import disclosure_for
from ..report_kit import maps as kmaps
from ..report_kit import share, style
from ..report_kit.pdf import MapFlowable
from ..report_kit.text import fmt_date, inline_markup
from . import checklist as ck

logger = logging.getLogger(__name__)

ACCENT = "#2f7d4f"
HOME, OVER = "#f5a524", "#d4006a"
#: Body text. An older reader holds this at arm's length: nothing they must read is under 9 points.
TEXT_PT, SMALL_PT = 11.5, 8.0
MIN_TEXT_PT = 9.0
MAP_W, MAP_H = 80 * mm, 74 * mm
MARGIN = 15 * mm


@dataclass
class SheetRequest:
    imovel: Dict[str, Any]
    points: List[Dict[str, str]]
    outline: Dict[str, Any]
    address: Mapping[str, Any] = field(default_factory=dict)
    overlapped: bool = False
    lang: str = "pt"


def link_of(req: SheetRequest) -> str:
    query = "&".join(f"{k}={link_value(k, v)}" for k, v in req.address.items() if v not in (None, ""))
    return f"{APP_URL}/?{query}" if query else APP_URL


def filename(req: SheetRequest) -> str:
    return f"camposcope_{ck.words(req.lang)['file']}_{req.imovel['cod_imovel']}.pdf"


# --------------------------------------------------------------------------- #
# The map
# --------------------------------------------------------------------------- #
def _overlap(req: SheetRequest) -> Dict[str, Any]:
    """Where other records cover this one. The neighbours were read moments ago: this is the cache."""
    if not req.overlapped:
        return {}
    from . import sicar, zones
    try:
        record = sicar.by_code(req.imovel["cod_imovel"])
        return zones.overlap_shape(req.outline, [o.geometry for o in sicar.overlapping(record)])
    except Exception as exc:                           # noqa: BLE001
        logger.warning("Sheet: no overlap outline: %s", type(exc).__name__)
        return {}


def _view(req: SheetRequest):
    return share.view_for([req.outline], 720, round(720 * MAP_H / MAP_W))


def _map_2008(req: SheetRequest) -> Optional[tuple[rk.MapComposition, str]]:
    """The same frame in the 2008 images and what to say of their dates. ``None`` where the set has no
    image or did not answer: the sheet is then the one page it always was."""
    if not SPOT_ENABLED:
        return None
    try:
        from . import layers, spot
        summary, _ = spot.coverage(req.outline)
        if not summary.get("has_coverage"):
            return None
        view = _view(req)
        comp = rk.MapComposition(view=view, vectors=[rk.VectorLayer(req.outline, stroke="#ffffff", width_pt=3.4),
                                                     rk.VectorLayer(req.outline, stroke=HOME, width_pt=2.0)])
        comp.backdrop = kmaps.fetch_thumbnail(layers.spot_image("spot_2008_visual", visualize=True), view, "jpg",
                                              timeout=45, cache_key="spot_2008_visual")
        return comp, ck.land_2008(summary, req.lang)
    except Exception as exc:                           # noqa: BLE001
        logger.warning("Sheet: no 2008 image: %s", type(exc).__name__)
        return None


def _map(req: SheetRequest) -> tuple[rk.MapComposition, str]:
    """The map and the line under it."""
    t = ck.words(req.lang)
    view = _view(req)
    vectors = [rk.VectorLayer(req.outline, stroke="#ffffff", width_pt=3.4),
               rk.VectorLayer(req.outline, stroke=HOME, width_pt=2.0)]
    over = _overlap(req)
    if over:
        vectors.append(rk.VectorLayer(over, stroke=OVER, width_pt=1.6, dash=(4, 2.5)))
    comp = rk.MapComposition(view=view, vectors=vectors)
    comp.legend = [rk.LegendItem(HOME, t["map_home"], kind="line")]
    if over:
        comp.legend.append(rk.LegendItem(OVER, t["map_overlap"], kind="line"))
    try:
        from .ee_client import get_ee
        get_ee()
        year = MAPBIOMAS_YEAR_END
        picked = kmaps.imagery_backdrop(view, year, fill=True)
        if picked:
            comp.backdrop = kmaps.fetch_thumbnail(picked[0], view, "jpg", timeout=45,
                                                  cache_key=f"backdrop-filled:{year}")
            small = view.longest_side_km <= kmaps.S2_MAX_KM
            return comp, t["map_credit" if small else "map_credit_landsat"].format(
                y=f"{year - 1}–{year + 1}" if small else year)
    except Exception as exc:                           # noqa: BLE001
        logger.warning("Sheet: no background image: %s", type(exc).__name__)
    return comp, t["map_none"]


# --------------------------------------------------------------------------- #
# The page
# --------------------------------------------------------------------------- #
class _Page:
    """Draws downwards from the top margin; ``y`` is where the next thing starts."""

    def __init__(self, c: canvas.Canvas, size: float):
        self.c, self.size = c, size
        self.w, self.h = A4
        self.y = self.h - MARGIN

    def text(self, markup: str, x: float, width: float, *, size: Optional[float] = None, bold: bool = False,
             color: str = style.INK, y: Optional[float] = None, gap: float = 0) -> float:
        """Draws a paragraph and returns its height. Moves ``y`` unless one is given."""
        from ..report_kit.pdf import _glyph_fallback
        pt = size or self.size
        p = Paragraph(_glyph_fallback(inline_markup(markup)), ParagraphStyle(
            "s", fontName=style.FONT_BOLD if bold else style.FONT_REGULAR, fontSize=pt, leading=pt * 1.28,
            textColor=colors.HexColor(color)))
        _, h = p.wrap(width, 1000)
        top = self.y if y is None else y
        p.drawOn(self.c, x, top - h)
        if y is None:
            self.y = top - h - gap
        return h


def _draw_2008(c: canvas.Canvas, req: SheetRequest, comp, credit: str, then) -> None:
    """The extra page: 2008 above, a recent image below, in the same frame."""
    t, imovel = ck.words(req.lang), req.imovel
    old, dates = then
    now = rk.MapComposition(view=comp.view, vectors=old.vectors)     # the same outline, nothing else
    now.backdrop = comp.backdrop
    p = _Page(c, TEXT_PT)
    left, full = MARGIN, p.w - 2 * MARGIN
    place = " / ".join(x for x in (imovel.get("municipio"), imovel.get("uf")) if x)
    p.text(t["y2008"], left, full, size=19, bold=True, color=ACCENT, gap=1.5 * mm)
    p.text(f"{t['property'].format(place=place)} · {imovel['cod_imovel']}", left, full, size=MIN_TEXT_PT, gap=3 * mm)
    p.text(t["y2008_why"], left, full, gap=1.5 * mm)
    p.text(f"**{dates}**", left, full, gap=4 * mm)
    for name, one, line in ((t["y2008_then"], old, t["y2008_credit"]), (t["y2008_now"], now, credit)):
        p.text(name, left, full, size=12.5, bold=True, gap=1 * mm)
        flow = MapFlowable(one, MAP_W * 1.12)
        flow.wrap(MAP_W * 1.12, 1000)
        flow.drawOn(c, left, p.y - flow.height)
        p.y -= flow.height + 1.5 * mm
        p.text(line, left, full, size=SMALL_PT, color=style.MUTED, gap=4 * mm)
    p.text(t["y2008_limit"], left, full)
    if p.y < MARGIN / 2:
        logger.warning("Record sheet: the 2008 page is %.0f points too long", MARGIN / 2 - p.y)
    c.showPage()


def _draw(req: SheetRequest, comp, credit: str, size: float, when: datetime, then=None) -> tuple[bytes, float]:
    """The PDF at one text size, and the room left above the bottom margin (negative: it does not fit)."""
    t, L = ck.words(req.lang), req.lang
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=A4, lang="pt-BR" if L == "pt" else "en")
    imovel = req.imovel
    place = " / ".join(p for p in (imovel.get("municipio"), imovel.get("uf")) if p)
    c.setTitle(f"{t['title']} · {place}")
    c.setAuthor("UmaTerra · Camposcope")
    p = _Page(c, size)
    left, full = MARGIN, p.w - 2 * MARGIN

    p.text("UmaTerra · Camposcope", left, full, size=SMALL_PT, color=style.MUTED, gap=1 * mm)
    p.text(t["title"], left, full, size=19, bold=True, color=ACCENT, gap=1.5 * mm)
    p.text(t["property"].format(place=place), left, full, size=12, bold=True, gap=0.5 * mm)
    p.text(f"{t['code']}: {imovel['cod_imovel']}", left, full, size=MIN_TEXT_PT, gap=4 * mm)

    # Map on the left; how to correct on the right.
    top = p.y
    flow = MapFlowable(comp, MAP_W)
    flow.wrap(MAP_W, 1000)
    flow.drawOn(c, left, top - flow.height)
    y = top - flow.height - 2.5 * mm
    for item in comp.legend:
        c.setStrokeColor(colors.HexColor(item.color))
        c.setLineWidth(2)
        c.setDash([4, 2.5] if item.color == OVER else [])
        c.line(left, y - 4, left + 7 * mm, y - 4)
        c.setDash()
        y -= p.text(item.label, left + 9 * mm, MAP_W - 9 * mm, size=MIN_TEXT_PT, y=y) + 1
    y -= p.text(credit, left, MAP_W, size=SMALL_PT - 1, color=style.MUTED, y=y) + 1
    map_end = y

    rx, rw = left + MAP_W + 7 * mm, full - MAP_W - 7 * mm
    y = top - p.text(t["how"], rx, rw, size=12.5, bold=True, y=top) - 1.5 * mm
    for n, (key, _, _) in enumerate(ck.HOW, 1):
        p.text(f"{n}.", rx, 6 * mm, bold=True, color=ACCENT, y=y)
        y -= p.text(t[key], rx + 6 * mm, rw - 6 * mm, y=y) + 1.6 * mm
    p.y = min(map_end, y) - 3 * mm

    # The points, with a box to tick beside the ones worth a look.
    for point in req.points:
        if point["state"] == ck.WAIT:
            point = {**point, "text": t["overlap_unknown"], "tag": t["tag_unknown"]}
        look = point["state"] == ck.LOOK
        c.setStrokeColor(colors.HexColor(style.INK if look else style.RULE))
        c.setLineWidth(1.1 if look else 0.6)
        if look:
            c.rect(left, p.y - 11.5, 10, 10, stroke=1, fill=0)
        else:
            c.circle(left + 5, p.y - 6.5, 1.8, stroke=0, fill=1)
        x, w = left + 7 * mm, full - 7 * mm
        p.text(f"**{point['title']}** · {point['tag']}", x, w, gap=0.4 * mm)
        p.text(" ".join(s for s in (point["text"], point["action"]) if s), x, w, gap=2.1 * mm)

    # Foot: the code to scan, what the page cannot see, whose data this is.
    p.y -= 1 * mm
    c.setStrokeColor(colors.HexColor(style.RULE))
    c.setLineWidth(0.6)
    c.line(left, p.y, left + full, p.y)
    p.y -= 2.5 * mm
    top, qr = p.y, 27 * mm
    matrix = share.qr_matrix(link_of(req))
    if matrix:
        cell = qr / len(matrix)
        c.setFillColor(colors.black)
        for r, row in enumerate(matrix):
            for k, dark in enumerate(row):
                if dark:
                    c.rect(left + k * cell, top - (r + 1) * cell, cell + 0.05, cell + 0.05, stroke=0, fill=1)
        c.linkURL(link_of(req), (left, top - qr, left + qr, top), relative=0)
    x, w = left + qr + 5 * mm, full - qr - 5 * mm
    p.text(t["unseen"], x, w, size=MIN_TEXT_PT, gap=1 * mm)
    if matrix:
        p.text(t["qr"], x, w, size=MIN_TEXT_PT, gap=1 * mm)
    p.text(disclosure_for(imovel, L), x, w, size=SMALL_PT, color=style.MUTED, gap=0.6 * mm)
    p.text(t["made"].format(q=fmt_date(imovel.get("queried_at"), L), d=fmt_date(when, L)), x, w, size=SMALL_PT,
           color=style.MUTED)
    c.showPage()
    if then and comp.backdrop:          # without today's image there is nothing to set beside it
        _draw_2008(c, req, comp, credit, then)
    c.save()
    return buf.getvalue(), min(p.y, top - qr) - 9 * mm


def build(req: SheetRequest, when: Optional[datetime] = None) -> bytes:
    """The PDF. Blocking: it may wait for the images. The record is always one page: the text goes from
    eleven and a half points down to nine when the points are long. A second page has the land in 2008,
    where there is an image of it."""
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(1) as pool:
        waiting = pool.submit(_map_2008, req)
        comp, credit = _map(req)
        then = waiting.result()
    when = when or datetime.now(timezone.utc)
    size = TEXT_PT
    while True:
        data, room = _draw(req, comp, credit, size, when, then)
        if room >= 0 or size <= MIN_TEXT_PT:
            if room < 0:
                logger.warning("Record sheet: %.0f points too long", -room)
            return data
        size -= 0.25
