"""The "Copy link" and "clear" buttons and what it says about privacy, for both pages.

One pair per page, over the map, where it is reached without scrolling the property card (drawn
twice: the side panel and the phone sheet).
"""

from __future__ import annotations

import reflex as rx

from .place_link import copy_link_button

#: A link to a property names it. The property's card says the same (``address_notice``), because a
#: phone has no hover and the address bar carries the same link.
WARNING = {
    "en": "This link identifies this rural property. Whoever has it can see its analysis.",
    "pt": "Este link identifica este imóvel rural. Quem o tiver pode ver a análise dele.",
    "es": "Este enlace identifica este inmueble rural. Quien lo tenga puede ver su análisis.",
    "fr": "Ce lien identifie cette propriété rurale. Quiconque l'a peut voir son analyse.",
}


#: Room at the end of the results, so that their last controls scroll clear of the "Built with
#: Reflex" badge the published site shows in the bottom right corner.
BADGE_CLEARANCE = "60px"


def share_button(selected, identified, language, accent: str, *, clear, clear_label) -> rx.Component:
    """Shown once an area is selected. ``identified``: the link names a registered property, not
    only a place, so it carries the warning. ``clear`` is the event that empties the selection."""
    look = {"variant": "solid", "color_scheme": accent}
    return rx.cond(
        selected,
        rx.flex(
            rx.box(
                rx.cond(identified,
                        copy_link_button(language, warning=WARNING, **look),
                        copy_link_button(language, **look)),
                box_shadow="0 2px 8px rgba(0,0,0,.25)", border_radius="var(--radius-2)",
            ),
            rx.icon_button(
                rx.icon("x"), on_click=clear, type="button", aria_label=clear_label, title=clear_label,
                variant="surface", color_scheme="gray", high_contrast=True, size="2",
                box_shadow="0 2px 8px rgba(0,0,0,.25)", background="var(--color-panel-solid)",
            ),
            # Side by side they would reach the legend on a phone.
            direction=rx.breakpoints(initial="column", md="row"), gap="6px", align="start",
            # Beside Leaflet's own column of buttons, below the legend (900) when that is open.
            position="absolute", top="12px", left="54px", z_index="890", class_name="cs-share",
        ),
    )
