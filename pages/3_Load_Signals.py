"""Load Signals: lag-driven calendar cycle simulator."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from utils import charts, data_loader, model_utils, theme  # noqa: E402

period = data_loader.period_slicer()
df = data_loader.filter_period(data_loader.load_data(), period)

bundle = model_utils.load_model()
importance = np.asarray(bundle["model"].feature_importances_, dtype=float)
correlations = data_loader.absolute_correlations(df)

theme.header(
    "Lag-Driven <em>Calendar Cycle Simulator</em>.",
    "The saved forest leans heavily on recent load. Calendar features add a smaller "
    "seasonal and daily correction on top of that history.",
    pills=[
        f"<b>{importance[6] * 100:.1f}%</b> from Load_Lag_1",
        f"<b>{importance[7] * 100:.1f}%</b> from Load_Lag_24",
        f"<b>{importance[8] * 100:.1f}%</b> from Load_Lag_168",
        "9 model features",
    ],
    snapshot_rows=data_loader.snapshot_rows(df),
)

c1, c2 = st.columns(2, gap="medium")
with c1:
    fig = charts.feature_importance(
        data_loader.FEATURES,
        importance,
        chart_title="What drives the Random Forest",
        height=290,
        top=9,
    )
    theme.chart_panel(fig, height=290)
with c2:
    fig = charts.horizontal_bars(
        correlations["Feature"],
        correlations["Correlation"],
        chart_title="Absolute correlation with load",
        color=theme.TEAL,
        height=290,
        label_size=15,
    )
    theme.chart_panel(fig, height=290)

c3, c4 = st.columns(2, gap="medium")
with c3:
    fig = charts.scatter(
        df,
        "Load_Lag_1",
        data_loader.TARGET,
        chart_title="Previous hour against current load",
        color=theme.COPPER,
        height=290,
        sample=3000,
    )
    theme.chart_panel(fig, height=290)
with c4:
    fig = charts.histogram(
        df[data_loader.TARGET],
        chart_title="Distribution of observed load",
        color=theme.BLUE,
        nbins=36,
        height=290,
        x_title="Load (MW)",
    )
    theme.chart_panel(fig, height=290)
