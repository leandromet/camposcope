"""The clear-day controls and the caption that always goes with the image, for both pages."""

from __future__ import annotations

import reflex as rx

from .layout import MUTED

_NOTES = ("scene_none", "scene_no_pair", "scene_failed")


def scene_controls(S) -> rx.Component:
    """For the legend. One click does all: it searches the first time, then only switches."""
    def button(view: str, label: str) -> rx.Component:
        on = S.scene_view == view
        return rx.button(
            S.tr[label], on_click=rx.cond(on, S.hide_scene, S.show_scene(view)),
            aria_pressed=on.to_string(), disabled=S.scene_running, size="1", width="100%",
            variant=rx.cond(on, "solid", "soft"),
        )

    return rx.vstack(
        rx.divider(),
        rx.text(S.tr["scene_title"], size="1", weight="medium"),
        button("new", "scene_clearest"),
        button("both", "scene_pair"),
        rx.box(
            rx.cond(S.scene_running,
                    rx.hstack(rx.spinner(size="1"), rx.text(S.tr["scene_running"], size="1"),
                              spacing="2", align="center")),
            rx.match(S.scene_note, *[(n, rx.text(S.tr[n], size="1")) for n in _NOTES], rx.fragment()),
            role="status", width="100%",
        ),
        rx.text(S.tr["scene_hint"], size="1", color=MUTED),
        spacing="2", width="100%",
    )


def scene_caption(S, language) -> rx.Component:
    """Date and satellite over the map, one on each side of the curtain when there are two."""
    def chip(scene) -> rx.Component:
        return rx.box(
            rx.text(rx.cond(language == "pt", scene["date_pt"], scene["date_en"]), size="2",
                    weight="bold", as_="span"),
            rx.text(" · ", scene["satellite"], size="1", as_="span"),
            rx.cond(scene["snowy"].to(bool), rx.text(" · ", S.tr["scene_snow"], size="1", as_="span")),
            background="rgba(20,20,20,.82)", color="white", padding="4px 10px",
            border_radius="var(--radius-2)",
        )

    return rx.cond(
        S.scene_view != "",
        rx.flex(
            rx.cond(S.scene_view == "both", chip(S.scene_old)),
            chip(S.scene_new),
            rx.icon_button(rx.icon("x"), on_click=S.hide_scene, type="button", size="1",
                           variant="surface", color_scheme="gray", background="var(--color-panel-solid)",
                           aria_label=S.tr["scene_hide"], title=S.tr["scene_hide"]),
            # Below the copy and clear buttons on a phone, which are stacked there.
            position="absolute", top=["108px", "108px", "56px"], left="54px",
            z_index="880", gap="6px", wrap="wrap", align="center", max_width="calc(100% - 66px)",
        ),
    )
