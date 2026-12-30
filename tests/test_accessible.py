"""What the accessibility audit of 30/12/2026 fixed, kept fixed: names, buttons, contrast, language."""
import json
import re

import pytest

from camposcope.components import accessible as a11y


@pytest.fixture(scope="module", params=["brazil", "canada"])
def page(request):
    if request.param == "brazil":
        from camposcope.pages.index import index as build
    else:
        from camposcope.canada.pages.index import canada_index as build
    return list(_walk(build()))


def _walk(component):
    yield component
    for child in getattr(component, "children", []):
        yield from _walk(child)


def _props(component) -> str:
    return json.dumps(component.render(), default=str, ensure_ascii=False)


def _text(component) -> str:
    return " ".join(str(getattr(c, "contents", "")) for c in _walk(component))


def _named(component) -> bool:
    own = dict(component.render(), children=[])
    return "aria-label" in json.dumps(own, default=str, ensure_ascii=False) or bool(_text(component).strip())


def _kind(component) -> str:
    return type(component).__name__


def test_every_button_has_a_name(page):
    nameless = [_props(c)[:200] for c in page if _kind(c) in ("Button", "IconButton") and not _named(c)]
    assert not nameless


def test_every_switch_is_in_a_label_or_named(page):
    inside = {id(c) for label in page if _kind(label) == "Label" for c in _walk(label)}
    for c in page:
        if _kind(c) in ("Switch", "Checkbox"):
            assert id(c) in inside or _named(c), _props(c)[:200]


def test_search_field_is_named(page):
    fields = [c for c in page if "search_placeholder" in json.dumps(dict(c.render(), children=[]), default=str, ensure_ascii=False)]
    assert fields and all(_named(c) for c in fields)


def test_nothing_clickable_is_only_a_box(page):
    """A box with a click handler is out of the keyboard's reach."""
    boxes = [c for c in page if _kind(c) in ("Box", "Flex", "HStack", "VStack", "Div", "Text")
             and "on_click" in getattr(c, "event_triggers", {})]
    assert not [_props(c)[:200] for c in boxes]


def test_no_control_inside_a_control(page):
    for c in page:
        if _kind(c) == "Button":
            inner = [_kind(x) for x in _walk(c) if x is not c]
            assert not {"Button", "IconButton", "Switch", "Checkbox"} & set(inner)


def test_landmarks_skip_link_and_map_name(page):
    whole = " ".join(json.dumps(dict(c.render(), children=[]), default=str, ensure_ascii=False) for c in page)
    for needed in ("banner", "main", a11y.MAIN_ID, "cs-skip", a11y.SKIP["en"], "The arrow keys move it"):
        assert needed in whole


def _contrast(one: str, two: str) -> float:
    def light(colour):
        parts = [int(colour[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        r, g, b = (p / 12.92 if p <= .04045 else ((p + .055) / 1.055) ** 2.4 for p in parts)
        return .2126 * r + .7152 * g + .0722 * b
    hi, lo = sorted((light(one), light(two)), reverse=True)
    return (hi + .05) / (lo + .05)


@pytest.mark.parametrize("colour", [c for pair in a11y._SOLID.values() for c in pair])
def test_white_on_the_buttons_is_readable(colour):
    assert _contrast("#ffffff", colour) >= 4.5


def test_css_keeps_focus_and_respects_reduced_motion():
    assert ":focus-visible" in a11y.CSS and "prefers-reduced-motion" in a11y.CSS


@pytest.mark.parametrize("page_file", ["pages/index.py", "canada/pages/index.py"])
def test_phone_sheet_reports_where_it_is(page_file):
    from pathlib import Path
    source = (Path(a11y.__file__).parents[1] / page_file).read_text()
    assert re.search(r"updateTab\(el, target\)", source)
    for needed in ("aria_valuemin", "aria_valuemax", "aria_valuenow", "'Enter'"):
        assert needed in source
