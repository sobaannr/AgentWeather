"""Shared page components (header, sections, health strip, alert cards, chart frame)."""
from __future__ import annotations

import html

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from . import data as D
from . import theme

PLOTLY_CONFIG = {
    "displaylogo": False,
    "modeBarButtonsToRemove": ["lasso2d", "select2d", "autoScale2d", "toggleSpikelines"],
    "toImageButtonOptions": {"format": "png", "scale": 2},
}


def esc(text) -> str:
    return html.escape(str(text if text is not None else ""))


def inject_css() -> None:
    st.markdown(theme.css(), unsafe_allow_html=True)


def page_header(eyebrow: str, title: str, subtitle: str = "", right: str = "") -> None:
    st.markdown(
        f"<div class='aw-header'><div><div class='aw-eyebrow'>{esc(eyebrow)}</div>"
        f"<div class='aw-title'>{esc(title)}</div>"
        + (f"<div class='aw-subtitle'>{esc(subtitle)}</div>" if subtitle else "")
        + f"</div><div class='aw-header-right'>{right}</div></div>",
        unsafe_allow_html=True,
    )


def section(title: str, caption: str = "") -> None:
    st.markdown(
        f"<div class='aw-section'><div class='aw-section-title'>{esc(title)}</div>"
        + (f"<div class='aw-section-caption'>{esc(caption)}</div>" if caption else "") + "</div>",
        unsafe_allow_html=True,
    )


def chart_title(title: str, caption: str = "") -> None:
    st.markdown(
        f"<div class='aw-chart-title'>{esc(title)}</div>"
        + (f"<div class='aw-chart-caption'>{esc(caption)}</div>" if caption else ""),
        unsafe_allow_html=True,
    )


def dot(status: str) -> str:
    return f"<span class='aw-dot' style='background:{theme.STATUS.get(status, theme.STATUS['neutral'])}'></span>"


def pill(text: str, status: str) -> str:
    return f"<span class='aw-pill'>{dot(status)}{esc(text)}</span>"


def health_strip(items: list[tuple[str, str, str]]) -> None:
    """items: (label, value, status) - status in good / warning / serious / critical / neutral."""
    cells = "".join(
        f"<div class='aw-health-item'><div class='aw-health-k'>{dot(s)}{esc(k)}</div>"
        f"<div class='aw-health-v'>{esc(v)}</div></div>" for k, v, s in items)
    st.markdown(f"<div class='aw-health'>{cells}</div>", unsafe_allow_html=True)


def alert_card(level: str, label: str, message: str, meta: str = "") -> None:
    status = theme.LEVEL_STATUS.get(level, "neutral")
    color = theme.STATUS[status]
    st.markdown(
        f"<div class='aw-alert' style='border-left-color:{color}'>"
        f"{pill(theme.LEVEL_LABEL.get(level, level.title()), status)}"
        f"<div class='aw-alert-title'>{esc(label)}</div>"
        f"<div class='aw-alert-body'>{esc(message)}</div>"
        + (f"<div class='aw-alert-meta'>{esc(meta)}</div>" if meta else "") + "</div>",
        unsafe_allow_html=True,
    )


def empty(message: str) -> None:
    st.markdown(f"<div class='aw-empty'>{esc(message)}</div>", unsafe_allow_html=True)


def no_data(message: str) -> None:
    """Empty state for a table: says so when the reason is that the store cannot be reached."""
    empty(message if D.store_reachable() else
          "The feature store cannot be reached right now. Data will appear here when it is available again.")


def stale_notice() -> None:
    """One notice above every page while no new data arrives."""
    since = D.stale_since()
    if since is None:
        return
    reason = ("The hourly pipeline has not saved new data since then." if D.store_reachable()
              else "The feature store cannot be reached right now.")
    st.markdown(
        f"<div class='aw-alert' role='status' style='margin-bottom:20px;border-left-color:{theme.STATUS['warning']}'>"
        f"{pill('Not live', 'warning')}"
        f"<div class='aw-alert-title'>Last updated {D.to_display(since):%d %b %Y, %H:%M} ({D.tz_label()}), "
        f"{esc(D.age_text(since))}</div>"
        f"<div class='aw-alert-body'>{reason} These pages show the last saved readings and forecasts, "
        "not current conditions. They return to live data by themselves.</div></div>",
        unsafe_allow_html=True)


def show(fig: go.Figure, *, key: str, data: pd.DataFrame | None = None, data_label: str = "View data table") -> None:
    """Render a chart; every chart can be paired with its data as a table view."""
    st.plotly_chart(fig, key=key, config=PLOTLY_CONFIG, theme=None, width="stretch")
    if data is not None and not data.empty:
        with st.expander(data_label):
            st.dataframe(data, hide_index=True, width="stretch")
