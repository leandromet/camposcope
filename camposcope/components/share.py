"""The "Copy link" button and what it says about privacy, for both pages.

One button per page, over the map: the property card is drawn twice (the side panel and the phone
sheet), and ``copy_link_button`` finds itself by a fixed id.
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


def share_button(selected, identified, language, accent: str) -> rx.Component:
    """Shown once an area is selected. ``identified``: the link names a registered property, not
    only a place, so it carries the warning."""
    look = {"variant": "solid", "color_scheme": accent}
    return rx.cond(
        selected,
        rx.box(
            rx.cond(identified,
                    copy_link_button(language, warning=WARNING, **look),
                    copy_link_button(language, **look)),
            # Beside Leaflet's own column of buttons, below the legend (900) when that is open.
            position="absolute", top="12px", left="54px", z_index="890",
            box_shadow="0 2px 8px rgba(0,0,0,.25)", border_radius="var(--radius-2)",
        ),
    )
