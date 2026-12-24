"""Visual system: colour roles, Plotly styling and page CSS.

Colours are assigned by the job they do:
  * categorical slots (fixed order) for identity, e.g. the three model families;
  * one blue for a single forecast series, a neutral grey for observed history;
  * a single-hue blue ramp for magnitude (heatmaps), blue <-> red with a grey midpoint for polarity;
  * status colours only for alert levels / health, always shown together with a text label;
  * the official US EPA category colours for AQI bands (a semantic scale, drawn as faint bands).
"""
from __future__ import annotations

from dataclasses import dataclass

import plotly.graph_objects as go
import streamlit as st

FONT = 'system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif'


@dataclass(frozen=True)
class Palette:
    mode: str
    surface: str
    page: str
    raised: str
    ink: str
    ink2: str
    grid: str
    axis: str
    border: str
    observed: str
    series: tuple[str, ...]
    diverging_mid: str


LIGHT = Palette(
    mode="light", surface="#ffffff", page="#f7f8fa", raised="#ffffff", ink="#191919", ink2="#666666",
    grid="#e7e7e7", axis="#c2c2c2", border="rgba(11,11,11,0.10)", observed="#8c8c8c",
    series=("#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"),
    diverging_mid="#efefef",
)
DARK = Palette(
    mode="dark", surface="#191919", page="#0e0e0e", raised="#1f1f1f", ink="#efefef", ink2="#9c9c9c",
    grid="#303030", axis="#474747", border="rgba(255,255,255,0.10)", observed="#7d7d7d",
    series=("#338ced", "#e76624", "#00a888", "#d28e05", "#e24d8b", "#0aac23", "#9887ef", "#eb6263"),
    diverging_mid="#383838",
)

STATUS = {"good": "#0aac23", "warning": "#fbb315", "serious": "#f18a59", "critical": "#dc3c3d", "neutral": "#9c9c9c"}
LEVEL_STATUS = {"advisory": "warning", "warning": "serious", "danger": "critical"}
LEVEL_LABEL = {"advisory": "Advisory", "warning": "Warning", "danger": "Danger"}

SEQ_BLUE = ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]

FAMILY_ORDER = ["sarimax", "random_forest", "lstm"]
FAMILY_LABEL = {
    "sarimax": "SARIMAX (statistical)",
    "random_forest": "Random Forest (classical ML)",
    "lstm": "LSTM (deep learning)",
    "baseline": "Naive baseline (24 h ago)",
}

# US EPA AQI categories (official colours; used only as faint background bands with text labels).
AQI_BANDS = [
    (0, 50, "Good", "#00e400"),
    (50, 100, "Moderate", "#ffff00"),
    (100, 150, "Unhealthy for sensitive groups", "#ff7e00"),
    (150, 200, "Unhealthy", "#ff0000"),
    (200, 300, "Very unhealthy", "#8f3f97"),
    (300, 500, "Hazardous", "#7e0023"),
]


def palette() -> Palette:
    """Follow the app's configured theme (.streamlit/config.toml); fall back to the viewer's theme."""
    try:
        base = st.get_option("theme.base")
        if base in ("light", "dark"):
            return DARK if base == "dark" else LIGHT
        return DARK if st.context.theme.type == "dark" else LIGHT
    except Exception:  # noqa: BLE001 - bare mode
        return LIGHT


def family_color(family: str) -> str:
    p = palette()
    if family in FAMILY_ORDER:
        return p.series[FAMILY_ORDER.index(family)]
    return p.observed


def diverging_scale() -> list:
    p = palette()
    return [[0.0, p.series[0]], [0.5, p.diverging_mid], [1.0, p.series[7]]]


def sequential_scale() -> list:
    ramp = SEQ_BLUE if palette().mode == "light" else list(reversed(SEQ_BLUE))
    return [[i / (len(ramp) - 1), c] for i, c in enumerate(ramp)]


def hex_alpha(hex_color: str, alpha: float) -> str:
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return f"rgba({r},{g},{b},{alpha})"


def style(fig: go.Figure, *, height: int = 320, legend: bool = True, hover: str | bool = "x unified",
          ytitle: str | None = None, xtitle: str | None = None, top: int | None = None) -> go.Figure:
    """Apply the shared chart chrome: hairline horizontal grid, no vertical grid, crosshair on hover."""
    p = palette()
    fig.update_layout(
        height=height,
        paper_bgcolor=p.surface,
        plot_bgcolor=p.surface,
        font=dict(family=FONT, size=12, color=p.ink2),
        margin=dict(l=4, r=12, t=top if top is not None else (34 if legend else 10), b=4),
        hovermode=hover,
        showlegend=legend,
        legend=dict(orientation="h", yanchor="bottom", y=1.01, x=0, xanchor="left",
                    font=dict(color=p.ink2, size=12), bgcolor="rgba(0,0,0,0)", itemclick="toggle"),
        hoverlabel=dict(bgcolor=p.raised, bordercolor=p.axis, font=dict(family=FONT, color=p.ink, size=12)),
        bargap=0.18,
        bargroupgap=0.06,
    )
    fig.update_xaxes(showgrid=False, linecolor=p.axis, tickcolor=p.axis, ticks="outside", ticklen=4,
                     zeroline=False, showspikes=True, spikemode="across", spikesnap="cursor",
                     spikecolor=p.axis, spikethickness=1, spikedash="solid", title_text=xtitle,
                     title_font=dict(color=p.ink2, size=12), automargin=True)
    fig.update_yaxes(showgrid=True, gridcolor=p.grid, gridwidth=1, zeroline=False, showline=False,
                     tickcolor=p.axis, title_text=ytitle, title_font=dict(color=p.ink2, size=12),
                     automargin=True)
    return fig


def now_marker(fig: go.Figure, x, row: int | None = None, col: int | None = None, label: str = "now") -> None:
    """Solid hairline at the current time (or the last update); labelled on single-panel charts."""
    p = palette()
    where = {} if row is None else {"row": row, "col": col}
    fig.add_vline(x=x, line_width=1, line_color=p.ink2, **where)
    if row is None:
        fig.add_annotation(x=x, y=1, yref="paper", text=label, showarrow=False, xanchor="left", yanchor="top",
                           xshift=4, font=dict(size=11, color=p.ink2))


def css() -> str:
    p = palette()
    return f"""
<style>
:root {{
  --aw-ink: {p.ink}; --aw-ink2: {p.ink2}; --aw-border: {p.border}; --aw-surface: {p.surface};
  --aw-page: {p.page}; --aw-grid: {p.grid}; --aw-accent: {p.series[0]};
}}
html, body, [class*="css"] {{ font-family: {FONT}; }}
.block-container {{ padding-top: 1.4rem; padding-bottom: 3rem; max-width: 1440px; }}
h1, h2, h3, h4 {{ letter-spacing: -0.01em; }}
[data-testid="stSidebar"] {{ border-right: 1px solid var(--aw-border); }}
.aw-brand {{ font-size: 18px; font-weight: 650; color: var(--aw-ink); letter-spacing: -0.01em; }}
.aw-brand-sub {{ font-size: 12.5px; color: var(--aw-ink2); margin-top: 2px; }}
.aw-header {{ display: flex; justify-content: space-between; align-items: flex-end; gap: 16px;
  border-bottom: 1px solid var(--aw-border); padding-bottom: 12px; margin-bottom: 18px; }}
.aw-eyebrow {{ font-size: 11.5px; color: var(--aw-ink2); text-transform: uppercase; letter-spacing: .08em;
  font-weight: 600; }}
.aw-title {{ font-size: 26px; font-weight: 650; color: var(--aw-ink); line-height: 1.2; margin-top: 2px; }}
.aw-subtitle {{ font-size: 14px; color: var(--aw-ink2); margin-top: 4px; }}
.aw-header-right {{ font-size: 12.5px; color: var(--aw-ink2); text-align: right; white-space: nowrap; }}
.aw-section {{ margin: 22px 0 8px 0; }}
.aw-section-title {{ font-size: 16px; font-weight: 620; color: var(--aw-ink); }}
.aw-section-caption {{ font-size: 13px; color: var(--aw-ink2); margin-top: 2px; }}
.aw-chart-title {{ font-size: 14px; font-weight: 600; color: var(--aw-ink); margin: 4px 0 0 0; }}
.aw-chart-caption {{ font-size: 12.5px; color: var(--aw-ink2); margin: 1px 0 2px 0; }}
.aw-health {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 10px;
  margin-bottom: 14px; }}
.aw-health-item {{ border: 1px solid var(--aw-border); border-radius: 8px; padding: 9px 12px;
  background: var(--aw-surface); }}
.aw-health-k {{ font-size: 11.5px; color: var(--aw-ink2); display: flex; align-items: center; gap: 6px; }}
.aw-health-v {{ font-size: 13.5px; color: var(--aw-ink); font-weight: 600; margin-top: 3px; }}
.aw-dot {{ width: 8px; height: 8px; border-radius: 50%; display: inline-block; flex: none; }}
.aw-pill {{ display: inline-flex; align-items: center; gap: 6px; padding: 2px 9px; border-radius: 999px;
  font-size: 11.5px; font-weight: 600; color: var(--aw-ink); border: 1px solid var(--aw-border);
  background: var(--aw-surface); }}
.aw-alert {{ border: 1px solid var(--aw-border); border-left-width: 4px; border-radius: 8px;
  padding: 10px 12px; margin-bottom: 8px; background: var(--aw-surface); }}
.aw-alert-title {{ font-size: 13.5px; font-weight: 620; color: var(--aw-ink); margin: 6px 0 4px 0; }}
.aw-alert-body {{ font-size: 13px; color: var(--aw-ink); line-height: 1.45; }}
.aw-alert-meta {{ font-size: 11.5px; color: var(--aw-ink2); margin-top: 6px; }}
.aw-muted {{ color: var(--aw-ink2); font-size: 13px; }}
.aw-empty {{ border: 1px dashed var(--aw-border); border-radius: 8px; padding: 18px; color: var(--aw-ink2);
  font-size: 13.5px; text-align: center; }}
[data-testid="stMetric"] {{ background: var(--aw-surface); }}
[data-testid="stMetricLabel"] p {{ font-size: 12.5px; color: var(--aw-ink2); }}
[data-testid="stMetricValue"] {{ font-size: 26px; font-weight: 620; }}
[data-testid="stExpander"] details {{ border-radius: 8px; }}
#MainMenu {{ visibility: hidden; }}
[data-testid="stToolbar"] [data-testid="stAppDeployButton"] {{ display: none; }}
</style>
"""
