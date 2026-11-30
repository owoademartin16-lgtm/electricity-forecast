"""Plotly figures for the Electricity Forecast dashboard."""

from __future__ import annotations

from typing import Iterable

import numpy as np
import pandas as pd
import plotly.graph_objects as go

from . import theme as t

FONT = "Inter, -apple-system, BlinkMacSystemFont, sans-serif"
CONFIG = t.PLOTLY_CONFIG

BAR_EDGE = dict(color=t.NAVY, width=1)
GRID = "rgba(16,47,58,.09)"


def base(fig: go.Figure, height: int = 300, legend: bool = False) -> go.Figure:
    """Apply the shared chart chrome to any figure."""
    entries = sum(
        1
        for trace in fig.data
        if getattr(trace, "showlegend", None) is not False and getattr(trace, "name", None)
    )
    top_margin = max(82, 32 + 23 * entries) if legend else 24
    fig.update_layout(
        height=height,
        margin=dict(l=8, r=10, t=top_margin, b=22),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=FONT, size=11, color=t.SUBTITLE),
        hoverlabel=dict(
            bgcolor=t.NAVY,
            bordercolor=t.NAVY,
            font=dict(family=FONT, size=11, color="#FFF9F0"),
        ),
        showlegend=legend,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.10,
            xanchor="right",
            x=1,
            font=dict(size=10, color=t.MUTED),
            bgcolor="rgba(255,255,255,.92)",
            bordercolor=t.BORDER,
            borderwidth=1,
            itemsizing="constant",
            tracegroupgap=2,
        ),
        bargap=0.42,
    )
    fig.update_xaxes(
        showgrid=False,
        zeroline=False,
        linecolor=t.BORDER,
        ticks="outside",
        tickcolor=t.BORDER,
        ticklen=3,
        tickfont=dict(size=12, color=t.MUTED),
        title_font=dict(size=11, color=t.MUTED),
    )
    fig.update_yaxes(
        showgrid=False,
        gridcolor=GRID,
        zeroline=False,
        linecolor="rgba(0,0,0,0)",
        tickfont=dict(size=12, color=t.MUTED),
        title_font=dict(size=11, color=t.MUTED),
    )
    return fig


def title(fig: go.Figure, text: str) -> go.Figure:
    fig.update_layout(
        title=dict(
            text=text,
            font=dict(family=FONT, size=12, color=t.NAVY),
            x=0,
            xanchor="left",
            y=0.98,
            pad=dict(b=6),
        )
    )
    return fig


def line(
    x: Iterable,
    y: Iterable,
    *,
    name: str,
    chart_title: str,
    color: str = t.COPPER,
    y_title: str = "",
    height: int = 300,
    fill: bool = False,
    legend: bool = False,
) -> go.Figure:
    fig = go.Figure(
        go.Scatter(
            x=list(x),
            y=list(y),
            mode="lines",
            name=name,
            line=dict(color=color, width=2.2, shape="spline", smoothing=0.35),
            fill="tozeroy" if fill else None,
            fillcolor="rgba(196,107,50,.10)" if fill else None,
            hovertemplate="%{x}<br><b>%{y:,.2f}</b><extra></extra>",
        )
    )
    if y_title:
        fig.update_yaxes(title_text=y_title)
    title(fig, chart_title)
    return base(fig, height=height, legend=legend)


def multi_line(
    frame: pd.DataFrame,
    x_col: str,
    series: list[tuple[str, str, str]],
    *,
    chart_title: str,
    y_title: str = "",
    height: int = 300,
) -> go.Figure:
    """Draw several lines from one frame. Each series is label, column, colour."""
    fig = go.Figure()
    for name, col, color in series:
        fig.add_trace(
            go.Scatter(
                x=frame[x_col],
                y=frame[col],
                mode="lines",
                name=name,
                line=dict(color=color, width=2.1, shape="spline", smoothing=0.3),
                hovertemplate="%{x}<br><b>%{y:,.2f}</b><extra></extra>",
            )
        )
    if y_title:
        fig.update_yaxes(title_text=y_title)
    title(fig, chart_title)
    return base(fig, height=height, legend=True)


def bars(
    labels: Iterable,
    values: Iterable,
    *,
    chart_title: str,
    color: str = t.TEAL,
    y_title: str = "",
    height: int = 300,
    label_size: int = 15,
    scale: bool = False,
    value_format: str = ".1f",
) -> go.Figure:
    labels = [str(v) for v in labels]
    values = np.asarray(list(values), dtype=float)
    marker = dict(line=BAR_EDGE)
    if scale:
        marker.update(
            color=values,
            colorscale=t.TEAL_SCALE,
            cmin=float(np.nanmin(values)) if len(values) else 0,
            cmax=float(np.nanmax(values)) if len(values) else 1,
            showscale=False,
        )
    else:
        marker["color"] = color
    suffix = "%" if value_format.endswith("%") else ""
    fmt = value_format.rstrip("%")
    text = [f"{v:{fmt}}{suffix}" for v in values]
    fig = go.Figure(
        go.Bar(
            x=labels,
            y=values,
            marker=marker,
            text=text,
            textposition="outside",
            textfont=dict(size=label_size, color=t.NAVY, family=FONT),
            hovertemplate="%{x}<br><b>%{y:,.2f}</b><extra></extra>",
        )
    )
    fig.update_xaxes(type="category")
    if y_title:
        fig.update_yaxes(title_text=y_title, range=[0, float(np.nanmax(values)) * 1.28])
    title(fig, chart_title)
    return base(fig, height=height)


def horizontal_bars(
    labels: Iterable,
    values: Iterable,
    *,
    chart_title: str,
    color: str = t.COPPER,
    height: int = 300,
    label_size: int = 15,
) -> go.Figure:
    labels = [str(v) for v in labels]
    values = np.asarray(list(values), dtype=float)
    fig = go.Figure(
        go.Bar(
            x=values,
            y=labels,
            orientation="h",
            marker=dict(color=color, line=BAR_EDGE),
            text=[f"{v:,.1f}" for v in values],
            textposition="outside",
            textfont=dict(size=label_size, color=t.NAVY, family=FONT),
            hovertemplate="%{y}<br><b>%{x:,.2f}</b><extra></extra>",
        )
    )
    fig.update_xaxes(range=[0, float(np.nanmax(values)) * 1.25 if len(values) else 1])
    fig.update_yaxes(autorange="reversed", showgrid=False)
    title(fig, chart_title)
    return base(fig, height=height)


def scatter(
    frame: pd.DataFrame,
    x_col: str,
    y_col: str,
    *,
    chart_title: str,
    color: str = t.BLUE,
    height: int = 300,
    sample: int | None = 2500,
) -> go.Figure:
    data = frame[[x_col, y_col]].dropna()
    if sample and len(data) > sample:
        data = data.sample(sample, random_state=7)
    fig = go.Figure(
        go.Scattergl(
            x=data[x_col],
            y=data[y_col],
            mode="markers",
            marker=dict(color=color, size=5, opacity=0.45, line=dict(width=0)),
            hovertemplate=f"%{{x:,.2f}}<br><b>%{{y:,.2f}}</b><extra></extra>",
        )
    )
    title(fig, chart_title)
    return base(fig, height=height)


def actual_vs_predicted(
    actual: np.ndarray,
    predicted: np.ndarray,
    *,
    chart_title: str = "Actual against predicted load",
    height: int = 330,
) -> go.Figure:
    actual = np.asarray(actual, dtype=float)
    predicted = np.asarray(predicted, dtype=float)
    fig = go.Figure()
    fig.add_trace(
        go.Scattergl(
            x=actual,
            y=predicted,
            mode="markers",
            name="Holdout rows",
            marker=dict(color=t.TEAL, size=5, opacity=0.5, line=dict(width=0)),
            hovertemplate="Actual %{x:,.2f}<br><b>Predicted %{y:,.2f}</b><extra></extra>",
        )
    )
    lo = float(min(np.nanmin(actual), np.nanmin(predicted)))
    hi = float(max(np.nanmax(actual), np.nanmax(predicted)))
    fig.add_trace(
        go.Scatter(
            x=[lo, hi],
            y=[lo, hi],
            mode="lines",
            name="Perfect fit",
            line=dict(color=t.COPPER, width=2, dash="dash"),
            hoverinfo="skip",
        )
    )
    title(fig, chart_title)
    return base(fig, height=height, legend=True)


def histogram(
    values: Iterable,
    *,
    chart_title: str,
    color: str = t.COPPER,
    nbins: int = 32,
    height: int = 300,
    x_title: str = "",
) -> go.Figure:
    fig = go.Figure(
        go.Histogram(
            x=list(values),
            nbinsx=nbins,
            marker=dict(color=color, line=dict(color="#FFFFFF", width=0.6)),
            hovertemplate="%{x}<br><b>%{y:,} rows</b><extra></extra>",
        )
    )
    if x_title:
        fig.update_xaxes(title_text=x_title)
    title(fig, chart_title)
    return base(fig, height=height)


def feature_importance(
    names: Iterable,
    values: Iterable,
    *,
    chart_title: str = "What drives the model",
    height: int = 330,
    top: int = 12,
) -> go.Figure:
    table = pd.DataFrame(
        {"feature": [str(v) for v in names], "value": np.asarray(list(values), dtype=float)}
    ).sort_values("value", ascending=False).head(top)
    table = table.sort_values("value")
    fig = go.Figure(
        go.Bar(
            x=table["value"],
            y=table["feature"],
            orientation="h",
            marker=dict(color=table["value"], colorscale=t.COPPER_SCALE, showscale=False, line=BAR_EDGE),
            text=[f"{v:.3f}" for v in table["value"]],
            textposition="outside",
            textfont=dict(size=14, color=t.NAVY, family=FONT),
            hovertemplate="%{y}<br><b>%{x:.4f}</b><extra></extra>",
        )
    )
    fig.update_xaxes(range=[0, float(table["value"].max()) * 1.3 if len(table) else 1])
    fig.update_yaxes(showgrid=False)
    title(fig, chart_title)
    return base(fig, height=height)
