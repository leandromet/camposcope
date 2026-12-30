"""The "image to share" part of the download dialog, for both pages."""

from __future__ import annotations

import reflex as rx

from .share import WARNING


def share_image_block(S, language, identified) -> rx.Component:
    """Only with a result. ``identified``: the area is a registered property, so it can be named."""
    def button(kind: str, icon: str) -> rx.Component:
        return rx.button(
            rx.cond(S.share_image_busy == kind, rx.spinner(size="1"), rx.icon(icon, size=14)),
            S.tr[f"share_image_{kind}"], on_click=S.make_share_image(kind),
            disabled=(S.share_image_busy != "") | S.history_running, size="2", variant="soft",
        )

    return rx.cond(
        S.has_history,
        rx.vstack(
            rx.divider(),
            rx.text(S.tr["share_image_title"], size="2", weight="medium"),
            rx.text(S.tr["share_image_desc"], size="1", color="var(--gray-11)", line_height="1.4"),
            rx.cond(
                identified,
                rx.vstack(
                    rx.el.label(
                        rx.checkbox(aria_label=S.tr["share_image_named"], checked=S.share_image_named, on_change=S.set_share_image_named,
                                    disabled=S.share_image_busy != "", size="2"),
                        rx.text(S.tr["share_image_named"], size="2", as_="span"),
                        display="flex", gap="8px", align_items="center", cursor="pointer",
                    ),
                    rx.cond(S.share_image_named, rx.callout(
                        rx.cond(language == "pt", WARNING_IMAGE["pt"], WARNING_IMAGE["en"]),
                        icon="triangle-alert", color_scheme="amber", size="1", width="100%")),
                    spacing="2", width="100%",
                ),
            ),
            rx.flex(button("phone", "smartphone"), button("link", "image"), button("map", "map"),
                    gap="8px", wrap="wrap", width="100%"),
            rx.box(
                rx.cond(S.share_image_busy != "", rx.text(S.tr["share_image_wait"], size="1")),
                rx.cond(S.share_image_failed, rx.text(S.tr["share_image_failed"], size="1",
                                                      color="var(--red-11)")),
                role="status", width="100%",
            ),
            spacing="3", align_items="start", width="100%",
        ),
    )


#: The link's own warning, about the picture that carries it.
WARNING_IMAGE = {
    "en": WARNING["en"].replace("This link", "This image"),
    "pt": WARNING["pt"].replace("Este link", "Esta imagem").replace("Quem o tiver", "Quem a tiver"),
}
