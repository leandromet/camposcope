"""Then and now: one line per group of land cover, a dot at each end of the series, one scale.

The start is a hollow dot and the end a full one, so the reading does not hang on colour. Each value
is written beside its dot: on a phone nobody can hover.
"""

from __future__ import annotations

from typing import Any, Dict, List

import plotly.graph_objects as go

ROW_PX = 42
HEAD_PX = 34
INK = "#444444"


def _shown(rows: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    return [r for r in rows if r["in_chart"]]


def then_and_now_height(rows: List[Dict[str, Any]]) -> int:
    return HEAD_PX + ROW_PX * max(1, len(_shown(rows))) + 8


def then_and_now_figure(rows: List[Dict[str, Any]], lang: str = "pt") -> go.Figure:
    fig, rows = go.Figure(), _shown(rows)
    for i, r in enumerate(rows):
        y, up = -i, r["pct_b"] >= r["pct_a"]
        fig.add_scatter(x=[r["pct_a"], r["pct_b"]], y=[y, y], mode="lines", hoverinfo="skip",
                        line=dict(color="#9a9a9a", width=2), showlegend=False)
        for end, left in (("a", up), ("b", not up)):
            color = r["color"]
            fig.add_scatter(
                x=[r[f"pct_{end}"]], y=[y], mode="markers+text", showlegend=False,
                text=[r[f"text_{end}"]], textposition="middle left" if left else "middle right",
                textfont=dict(size=11, color=INK),
                marker=dict(size=12, color="#ffffff" if end == "a" else color,
                            line=dict(color=color if end == "a" else INK, width=3 if end == "a" else 1)),
                hovertemplate=f"<b>{r['label']}</b><br>{r[f'year_{end}']}: {r[f'text_{end}']}"
                              f" ({r[f'ha_{end}']})<extra></extra>",
            )
        fig.add_annotation(x=0, y=y, yshift=17, text=r["label"], showarrow=False, xanchor="left",
                           font=dict(size=11, color=INK))
    for key, fill in (("year_a", "#ffffff"), ("year_b", INK)):
        if rows:
            fig.add_scatter(x=[None], y=[None], mode="markers", name=str(rows[0][key]),
                            marker=dict(size=10, color=fill, line=dict(color=INK, width=2)))
    fig.update_layout(
        template="plotly_white", height=then_and_now_height(rows), dragmode=False,
        margin=dict(l=4, r=4, t=HEAD_PX, b=8),
        legend=dict(orientation="h", x=0, y=1, yanchor="bottom", yref="paper", font=dict(size=11),
                    itemclick=False, itemdoubleclick=False),
        # Room on both sides for the values beside dots at 0 and at 100.
        xaxis=dict(range=[-16, 116], showgrid=False, zeroline=False, showticklabels=False, fixedrange=True),
        yaxis=dict(range=[-len(rows) + 0.45, 0.62], visible=False, fixedrange=True),
        shapes=[dict(type="line", x0=x, x1=x, y0=0, y1=1, yref="paper", layer="below",
                     line=dict(color="rgba(0,0,0,0.08)", width=1)) for x in (0, 50, 100)],
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
    )
    return fig


__all__ = ["then_and_now_figure", "then_and_now_height"]
