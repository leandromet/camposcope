"""Ground heat, one line per year series: colour says day or night, the line's style says where."""

from __future__ import annotations

from typing import Any, Dict, List

import plotly.graph_objects as go

DAY, NIGHT = "#c2410c", "#3b5bdb"
_WORDS = {"pt": {"day": "Dia", "night": "Noite", "property": "área escolhida", "around": "entorno",
                 "axis": "Superfície do chão (°C)"},
          "en": {"day": "Day", "night": "Night", "property": "selected area", "around": "surroundings",
                 "axis": "Ground surface (°C)"}}


def heat_figure(rows: List[Dict[str, Any]], lang: str = "pt") -> go.Figure:
    t, fig = _WORDS.get(lang, _WORDS["pt"]), go.Figure()
    for part, color in (("day", DAY), ("night", NIGHT)):
        for zone in ("property", "around"):
            line = {r["year"]: r[part] for r in rows if r["zone"] == zone and r.get(part) is not None}
            if not line:
                continue
            years = list(range(min(line), max(line) + 1))       # a missing year is a gap, not a slope
            name = f"{t[part]}, {t[zone]}"
            fig.add_scatter(
                x=years, y=[line.get(y) for y in years], name=name, mode="lines+markers",
                line=dict(color=color, width=2.5 if zone == "property" else 1.8,
                          dash="solid" if zone == "property" else "dot"),
                marker=dict(size=5, color=color if zone == "property" else "#ffffff",
                            line=dict(color=color, width=1.5)),
                hovertemplate=f"<b>{name}</b><br>%{{x}}: %{{y:.1f}} °C<extra></extra>")
    fig.update_layout(
        template="plotly_white", height=320, dragmode=False, margin=dict(l=48, r=8, t=8, b=70),
        legend=dict(orientation="h", yanchor="top", y=-0.14, x=0, font=dict(size=10)),
        xaxis=dict(showgrid=False, dtick=4, tickfont=dict(size=10), fixedrange=True),
        yaxis=dict(title=t["axis"], gridcolor="rgba(0,0,0,0.06)", zeroline=False, fixedrange=True),
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
    return fig


__all__ = ["heat_figure"]
