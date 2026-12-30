"""The side panel's areas, the layers over the map and the land-cover grid (components/fold.py)."""

from __future__ import annotations

import re

from camposcope.components import fold
from camposcope.components.cover_view import overview
from camposcope.pages.index import _map, _sidebar
from camposcope.translations import get_translations


def test_nothing_is_cut_without_the_script():
    cut = [r for r in re.findall(r"([^{}]+)\{[^{}]*max-height: var\(--cs-fold\)", fold.CSS)]
    assert cut and all("[data-long]" in r for r in cut)
    assert "data-long" in fold.SCRIPT and "focusin" in fold.SCRIPT


def test_the_disclosure_stays_outside_the_area_that_closes():
    """Constraint C4: it is permanent, so closing the card must not hide it."""
    from camposcope.components import cadastro

    text = str(cadastro._imovel_details_card())
    inside, outside = text.rsplit("cs-fold-more", 1)
    assert "disclosure" not in inside and "disclosure" in outside


def test_the_layers_are_over_the_map_and_not_in_the_side_panel():
    assert "map-layers" in str(_map())
    assert "toggle_biomes" not in str(_sidebar())


def test_the_land_cover_grid_has_its_four_parts_in_reading_order():
    from camposcope.components.export_widgets import chart_box
    from camposcope.state import AppState
    import reflex as rx

    text = str(overview(AppState, chart_box, "w", "f", rx.text("YEARS")))
    assert text.index("cover_sentence") < text.index("cover_difference") < text.index("then_now_figure") < text.index("YEARS")


def test_both_languages_have_the_two_labels():
    for lang in ("pt", "en"):
        assert get_translations(lang)["fold_more"] and get_translations(lang)["fold_less"]


def test_the_choice_between_registrations_appears_over_the_map():
    """In the scrolled side panel it was out of sight, and the click seemed to do nothing."""
    assert "dismiss_candidates" in str(_map()) and "cs-choose" in str(_map())
    assert "dismiss_candidates" not in str(_sidebar())      # the municipality list may still choose
