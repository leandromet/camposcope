"""The simple view of land cover: every class in one group, the same total, colours told apart."""

from __future__ import annotations

import itertools

import pytest

from camposcope.canada.config import aafc
from camposcope.canada.config.cover_groups import ACI_SCHEME
from camposcope.config import mapbiomas as mb
from camposcope.config.cover_groups import COLORS, MAPBIOMAS_SCHEME

BRAZIL = (MAPBIOMAS_SCHEME, mb.MAPBIOMAS_LABELS_PT)
CANADA = (ACI_SCHEME, aafc.ACI_LABELS_EN)

# Machado et al. 2009, severity 1
_SIGHT = {
    "normal": None,
    "deuter": [[.367322, .860646, -.227968], [.280085, .672501, .047413], [-.011820, .042940, .968881]],
    "protan": [[.152286, 1.052583, -.204868], [.114503, .786281, .099216], [-.003882, -.048116, 1.051998]],
    "tritan": [[1.255528, -.076749, -.178779], [-.078411, .930809, .147602], [.004733, .691367, .303900]],
}


def _oklab(color, m):
    c = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in c]
    if m:
        c = [min(1, max(0, sum(a * b for a, b in zip(row, c)))) for row in m]
    r, g, b = c
    x = (.4122214708 * r + .5363325363 * g + .0514459929 * b) ** (1 / 3)
    y = (.2119034982 * r + .6806995451 * g + .1073969566 * b) ** (1 / 3)
    z = (.0883024619 * r + .2817188376 * g + .6299787005 * b) ** (1 / 3)
    return (.2104542553 * x + .793617785 * y - .0040720468 * z,
            1.9779984951 * x - 2.428592205 * y + .4505937099 * z,
            .0259040371 * x + .7827717662 * y - .808675766 * z)


def _distance(a, b):
    return min(100 * sum((p - q) ** 2 for p, q in zip(_oklab(a, m), _oklab(b, m))) ** .5
               for m in _SIGHT.values())


@pytest.mark.parametrize("scheme, labels", [BRAZIL, CANADA])
def test_groups_are_about_eight_and_named_in_both_languages(scheme, labels):
    assert 8 <= len(scheme.order) <= 9
    for lang in ("pt", "en"):
        assert set(scheme.labels[lang]) == set(scheme.order)
    assert all(scheme.group_of(code) in scheme.order for code in labels)


def test_only_unseen_or_undescribed_classes_fall_into_no_data():
    lost = {c for c in mb.MAPBIOMAS_LABELS_PT if MAPBIOMAS_SCHEME.group_of(c) == "no_data"}
    assert lost == {0, 27, 146, 435, 466}
    for collection_class in (3, 4, 9, 15, 21, 24, 33, 39, 62, 75, 84, 91):
        assert MAPBIOMAS_SCHEME.group_of(collection_class) != "no_data"


@pytest.mark.parametrize("scheme, labels", [BRAZIL, CANADA])
def test_simple_and_full_have_the_same_total(scheme, labels):
    full = [{"zone_key": z, "zone_label": z, "year": y, "class_id": c, "area_ha": (i + 1) * 0.37 + y % 7}
            for z in ("a", "b") for y in (2001, 2002) for i, c in enumerate(labels)]
    simple = scheme.rows(full)
    assert len(simple) < len(full)
    for z, y in itertools.product(("a", "b"), (2001, 2002)):
        total = [sum(r["area_ha"] for r in rows if (r["zone_key"], r["year"]) == (z, y))
                 for rows in (full, simple)]
        assert total[0] == pytest.approx(total[1], abs=1e-9)
    assert {"class_pt", "class_en", "color", "zone_label"} <= set(simple[0])


@pytest.mark.parametrize("scheme", [MAPBIOMAS_SCHEME, ACI_SCHEME])
def test_colours_are_told_apart_by_every_kind_of_sight(scheme):
    colors = [COLORS[k] for k in scheme.order]
    assert min(_distance(a, b) for a, b in itertools.combinations(colors, 2)) >= 6
    assert min(_distance(a, b) for a, b in zip(colors, colors[1:])) >= 8


@pytest.mark.parametrize("page", ["brazil", "canada"])
def test_the_chart_and_the_table_agree_in_both_views(page):
    from types import SimpleNamespace

    if page == "brazil":
        from camposcope.components.charts import land_cover_history_figure as figure
        from camposcope.state._analysis import AnalysisMixin as mixin
        scheme, labels, color = MAPBIOMAS_SCHEME, mb.MAPBIOMAS_LABELS_PT, mb.color
    else:
        from camposcope.canada.components.charts import land_cover_history_figure as figure
        from camposcope.canada.state._cover import CanadaCoverMixin as mixin
        scheme, labels, color = ACI_SCHEME, aafc.ACI_LABELS_EN, aafc.color
    english = mb.MAPBIOMAS_LABELS_EN if page == "brazil" else labels
    full = [{"zone_key": "a", "zone_label": "a", "year": y, "class_id": c, "area_ha": 1.5 + i,
             "class_pt": labels[c], "class_en": english[c], "color": color(c)}
            for y in (2001, 2002) for i, c in enumerate(list(labels)[:20])]
    totals = []
    for rows, grouped in ((full, False), (scheme.rows(full), True)):
        fig = figure(rows, grouped=grouped, lang="en")
        table = mixin._breakdown(SimpleNamespace(), rows, 2002, "en")
        assert {b.name for b in fig.data} == {r["class_label"] for r in table}
        assert {b.marker.color for b in fig.data} == {r["color"] for r in table}
        totals += [sum(b.y[1] for b in fig.data), sum(r["area_ha"] for r in table)]
    assert totals == pytest.approx([totals[0]] * 4)
