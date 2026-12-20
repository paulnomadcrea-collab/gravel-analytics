"""
Gravel Coach V2 — Design tokens & color palette.

Single source of truth for colors, fonts, Plotly layout defaults.
"""
from __future__ import annotations

# ── Color palette ──
C = {
    "bg":         "#f1efeb",
    "bg_alt":     "#e8e6e1",
    "card":       "#fbfaf8",
    "card_hover": "#ffffff",
    "sidebar":    "#2a3f34",
    "muted":      "#e9e7e2",
    "border":     "#e3e0da",
    "border_l":   "#cfccc5",
    "text":       "#1f2e26",
    "text2":      "#4a5851",
    "text_m":     "#8d928d",
    "text_d":     "#b3b6b1",
    "primary":    "#2d4a3c",
    "primary_h":  "#3b5d4c",
    "primary_fg": "#f6f4ef",
    "accent":     "#4f8a63",
    "accent_h":   "#5f9d74",
    "red":        "#b8503f",
    "red_h":      "#c9695a",
    "yellow":     "#b89a3c",
    "blue":       "#4f7f9c",
    "chart1":     "#2d4a3c",
    "chart2":     "#7fb391",
    "chart3":     "#b89a3c",
    "chart4":     "#4f7f9c",
    "chart5":     "#b8503f",
    "chart6":     "#7a62b5",
}

# ── Chart colors list for Plotly sequences ──
CHART_COLORS = [C["chart1"], C["chart2"], C["chart3"], C["chart4"], C["chart5"], C["chart6"]]

# ── Zone colors (Z1–Z7) ──
ZONE_COLORS = ["#4f7f9c", "#4f8a63", "#9bb04a", "#b89a3c", "#c98a4a", "#b8503f", "#8a4a8a"]

# ── Plotly layout defaults ──
PLOTLY_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Manrope, sans-serif", color=C["text2"], size=12),
    margin=dict(l=0, r=0, t=30, b=0),
    xaxis=dict(
        gridcolor="rgba(141,146,141,0.25)",
        zerolinecolor="rgba(141,146,141,0.25)",
        tickfont=dict(size=11),
    ),
    yaxis=dict(
        gridcolor="rgba(141,146,141,0.25)",
        zerolinecolor="rgba(141,146,141,0.25)",
        tickfont=dict(size=11),
    ),
    legend=dict(
        font=dict(size=11, color=C["text2"]),
        bgcolor="rgba(0,0,0,0)",
        borderwidth=0,
    ),
    hoverlabel=dict(bgcolor=C["card"], font_size=12, font_family="Manrope"),
)


def apply_plotly_theme(fig, height: int = 320, **overrides):
    """Apply the Gravel Coach theme to any Plotly figure."""
    layout = {**PLOTLY_LAYOUT, "height": height, **overrides}
    fig.update_layout(**layout)
    return fig
