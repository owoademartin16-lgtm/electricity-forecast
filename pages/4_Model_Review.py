"""Model Review: holdout fit and residual spread."""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from utils import analysis, charts, data_loader, theme  # noqa: E402

period = data_loader.period_slicer()
df = data_loader.filter_period(data_loader.load_data(), period)

holdout = data_loader.filter_period(analysis.holdout_results(), period)
sample = holdout.sample(min(3000, len(holdout)), random_state=11)
results = analysis.MODEL_RESULTS
best = results[0]

theme.header(
    "Judge the <em>model</em>.",
    "Holdout fit and residual spread behind the headline errors.",
    pills=[
        f"<b>{best['r2']:.4f}</b> holdout R2",
        f"<b>{analysis.mw(best['mae'], 2)}</b> MAE",
        f"<b>{analysis.mw(best['rmse'], 2)}</b> RMSE",
        "31,487 holdout rows",
    ],
    snapshot_rows=data_loader.snapshot_rows(df),
)

c1, c2 = st.columns(2, gap="medium")
with c1:
    fig = charts.bars(
        [r["model"] for r in results],
        [r["r2"] for r in results],
        chart_title="Holdout R2 by model",
        color=theme.TEAL,
        y_title="R2",
        height=282,
        label_size=15,
        value_format=".4f",
    )
    fig.update_xaxes(tickangle=-20)
    theme.chart_panel(fig, height=282)
with c2:
    fig = charts.bars(
        [r["model"] for r in results],
        [r["mae"] for r in results],
        chart_title="Mean absolute error by model",
        color=theme.COPPER,
        y_title="MAE (MW)",
        height=282,
        label_size=15,
        value_format=".0f",
    )
    fig.update_xaxes(tickangle=-20)
    theme.chart_panel(fig, height=282)

c3, c4 = st.columns(2, gap="medium")
with c3:
    fig = charts.actual_vs_predicted(
        sample["Actual"],
        sample["Predicted"],
        chart_title="Actual against predicted load",
        height=282,
    )
    theme.chart_panel(fig, height=282)
with c4:
    fig = charts.histogram(
        sample["Residual"],
        chart_title="Holdout residuals",
        color=theme.BLUE,
        nbins=36,
        height=282,
        x_title="Predicted minus actual (MW)",
    )
    theme.chart_panel(fig, height=282)
