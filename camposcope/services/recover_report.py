"""The "Recuperar" page as a PDF or HTML, in the look of the property report (services/report.py).

The identification is that report's own section. Every sentence and number is the one on the page
(``state/_recover.py``), so the file and the screen cannot disagree.
"""

from __future__ import annotations

import base64
import io
import logging
from datetime import datetime, timezone
from typing import Any, Dict, List, Mapping, Optional, Sequence

from .. import report_kit as rk
from ..config.citation import CITATION_TEXT
from ..report_kit.maps import MapView, fetch_thumbnail, imagery_backdrop
from ..report_kit.model import LegendItem, MapComposition, VectorLayer
from . import report

logger = logging.getLogger(__name__)

SQUARES_ALPHA = 0.75
SPRING = "#00a5e0"


def squares_on(view: MapView, picture: Mapping[str, Any]) -> bytes:
    """The page's picture of the squares, placed on the frame of a report map."""
    from PIL import Image

    (south, west), (north, east) = picture["bounds"]
    image = Image.open(io.BytesIO(base64.b64decode(picture["url"].split(",", 1)[1]))).convert("RGBA")
    k = 2                                      # twice the map's points, so that the grid lines stay thin
    w, h = view.px_w * k, view.px_h * k
    (x0, y0), (x1, y1) = view.to_frac(west, north), view.to_frac(east, south)
    size = max(1, round((x1 - x0) * w)), max(1, round((y1 - y0) * h))
    image = image.resize(size, Image.Resampling.LANCZOS if size[0] < image.width else Image.Resampling.NEAREST)
    image.putalpha(image.getchannel("A").point(lambda a: int(a * SQUARES_ALPHA)))
    sheet = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sheet.paste(image, (round(x0 * w), round(y0 * h)))
    out = io.BytesIO()
    sheet.save(out, "PNG", optimize=True)
    return out.getvalue()


def recover_map(geojson: Mapping[str, Any], picture: Mapping[str, Any], points: Sequence[Sequence[float]],
                kinds: Sequence[Mapping[str, str]], t: Mapping[str, str], square: str) -> rk.MapFigure:
    """The squares over satellite imagery; without the imagery, over white."""
    view = MapView.from_geojson([geojson], "full")
    year = datetime.now(timezone.utc).year - 1
    backdrop, credit = None, ""
    try:
        from .ee_client import get_ee

        get_ee()
        found = imagery_backdrop(view, year)
        if found:
            backdrop = fetch_thumbnail(found[0], view, "jpg", cache_key=f"s2:{year}")
            credit = found[1]
    except Exception as exc:                   # noqa: BLE001
        logger.warning("The image under the squares failed: %s", exc)
    vectors = [VectorLayer(dict(geojson), stroke="#c2410c", width_pt=1.6)]
    legend = [LegendItem(k["color"], k["name"]) for k in kinds]
    legend.append(LegendItem("#c2410c", t["rec_pdf_boundary"], "line"))
    if points:
        vectors += [VectorLayer({"type": "Point", "coordinates": list(p)}, stroke="#ffffff", width_pt=0.6,
                                fill=SPRING, point_radius_pt=2.2) for p in points]
        legend.append(LegendItem(SPRING, t["rec_pdf_spring"]))
    comp = MapComposition(view=view, backdrop=backdrop, overlays=[squares_on(view, picture)], vectors=vectors,
                          legend=legend, attribution=credit)
    return rk.MapFigure(comp, t["rec_pdf_map"].format(s=square))


def build(*, view: Mapping[str, Any], species: Mapping[str, Any], figure: Optional[rk.MapFigure],
          t: Mapping[str, str], lang: str, generated_at: Optional[datetime] = None, **prop: Any) -> rk.Report:
    """``view`` and ``species`` are the page's own ready sentences; ``prop`` the property's fields,
    as ``build_imovel_report`` takes them."""
    base = report.build_imovel_report(
        **prop, lang=lang, generated_at=generated_at,
        options=report.ReportOptions(maps=False, figures=False, tables=False))
    own = {s.key: s for s in base.sections}
    real = prop["imovel"].get("kind") != "square"
    say = lambda *texts: [rk.Paragraph(x) for x in texts if x]                       # noqa: E731
    bullets = lambda *texts: [rk.Paragraph("• " + x) for x in texts if x]            # noqa: E731

    sections: List[rk.Section] = [own["disclosure"]]
    sections[0].blocks.append(rk.Callout(t["rec_notice"], kind="warning"))
    sections.append(own["identification"])
    sections.append(rk.Section(t["rec_h_native"], say(view["native"], view["native_2008"], view["change"]) + ([figure] if figure else []),
                               key="native"))
    if real:
        sections.append(rk.Section(t["rec_h_reserve"], [
            *say(view["usual"], view["why"], view["reference"]),
            *([] if view["chosen_usual"] else say(t["rec_pdf_chosen"].format(p=view["chosen"]))),
            rk.Table([t["rec_col_date"], t["rec_col_then"], t["rec_col_now"]],
                     [[r["what"], r["then"], r["now"]] for r in view["dates"]], t["rec_pdf_cap_dates"],
                     align=["l", "r", "r"]),
            rk.Paragraph(f"**{view['result']}**"),
            *say(view["law_2008"], view["law_after"]),
            rk.Paragraph(f"**{t['rec_ask']}**"),
            *bullets(*(t[f"rec_ask_{i}"] for i in range(1, 7)))], key="reserve"))
    else:
        sections[-1].blocks += say(t["rec_square"])
    sections.append(rk.Section(t["rec_h_order"], [
        *say(view["order_note"], t["rec_small"] if view["small"] else ""),
        rk.Table([t["rec_col_kind"], t["rec_col_squares"], t["rec_col_ha"]],
                 [[k["name"], k["squares"], k["ha"]] for k in view["kinds"]], t["rec_pdf_cap_squares"].format(s=view["square"]),
                 align=["l", "r", "r"])], key="order"))
    sections.append(rk.Section(t["rec_h_protect"], say(
        view["springs"], view["rivers"], view["strip"], view["strip_2008"], view["steep"], view["protect_note"]), key="protect"))
    sections.append(rk.Section(t["rec_h_species"], _species(species, t), key="species"))
    if real and view["steps"]:
        sections.append(rk.Section(t["rec_h_steps"], [
            *say(view["steps_note"]),
            rk.Table([t["rec_col_years"], t["rec_col_what"], t["rec_col_ha"]],
                     [[s["years"], s["what"], s["ha"]] for s in view["steps"]], t["rec_pdf_cap_steps"],
                     align=["l", "l", "r"])], key="steps"))
    if real:
        sections.append(rk.Section(t["rec_h_cra"], [
            *say(t["rec_cra_above"] if view["above"] else t["rec_cra_below"], view["compare"] if view["above"] else ""),
            *bullets(*(t[f"rec_cra_{i}"] for i in (1, 2, 3)))], key="cra"))
    sections.append(rk.Section(t["rec_h_sources"], [
        rk.Citation(CITATION_TEXT, [x.strip().rstrip(".") + "." for x in t["rec_sources"].split(". ") if x.strip()]
                    + [f"{t['rec_law']}. {LAW_URL}"])], key="sources"))
    meta = base.meta
    meta.title = t["rec_title"]
    return rk.Report(meta, sections)


def _species(species: Mapping[str, Any], t: Mapping[str, str]) -> List[rk.Block]:
    if not species:
        return [rk.Paragraph(t["rec_sp_failed"])]
    out: List[rk.Block] = [rk.Paragraph(x) for x in (
        species["where"], species["open"], t["rec_sp_none"] if species["none"] else "") if x]
    for key in ("tree", "small", "animals"):
        if species[key]:
            out.append(rk.Table([t["rec_sp_col_name"], t["rec_pdf_common"], t["rec_sp_col_records"]],
                                [[r["name"], r["common"] or "—", r["records"]] for r in species[key]],
                                t["rec_sp_" + key], align=["l", "l", "r"]))
    if species["animals"]:
        out.append(rk.Paragraph(t["rec_sp_animals_note"]))
    return [*out, rk.Paragraph(t["rec_sp_note"])]


LAW_URL = "https://www2.camara.leg.br/legin/fed/lei/2012/lei-12651-25-maio-2012-613076-normaatualizada-pl.html"


def filename(imovel: Dict[str, Any], fmt: str, when: Optional[datetime] = None) -> str:
    return report.report_filename(imovel, fmt, when).replace("camposcope_", "camposcope_recuperar_", 1)


__all__ = ["LAW_URL", "build", "filename", "recover_map", "squares_on"]
