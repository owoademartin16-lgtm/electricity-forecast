"""Overview: the shape of hourly electricity demand."""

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

monthly = data_loader.monthly_means(df)
hourly = data_loader.hourly_means(df)
daily = data_loader.daily_means(df)
daytype = data_loader.daytype_means(df)

average_load = df[data_loader.TARGET].mean()

theme.header(
    "Overview of the <em>dashboard</em>.",
    "A chart-led view of hourly electricity demand, from the half-year trend "
    "down to the daily rhythm.",
    pills=[
        f"<b>{len(df):,}</b> load records",
        f"<b>{analysis.mw(average_load)}</b> average load",
        "<b>0.9025</b> holdout R2",
        "January to June 2026",
    ],
    snapshot_rows=data_loader.snapshot_rows(df),
)

c1, c2 = st.columns(2, gap="medium")
with c1:
    fig = charts.line(
        daily["Date"],
        daily["Load"],
        name="Daily mean",
        chart_title="Electricity load over time",
        color=theme.TEAL,
        y_title="Average load (MW)",
        height=278,
    )
    theme.chart_panel(fig, height=278)
with c2:
    fig = charts.bars(
        monthly["MonthName"],
        monthly["Load"],
        chart_title="Average load by month",
        color=theme.COPPER,
        y_title="Average load (MW)",
        height=278,
        label_size=15,
        value_format=".0f",
    )
    theme.chart_panel(fig, height=278)

c3, c4 = st.columns(2, gap="medium")
with c3:
    fig = charts.bars(
        hourly["HourLabel"],
        hourly["Load"],
        chart_title="Average demand by hour of day",
        color=theme.BLUE,
        y_title="Average load (MW)",
        height=278,
        label_size=15,
        value_format=".0f",
    )
    fig.update_xaxes(tickangle=-45)
    theme.chart_panel(fig, height=278)
with c4:
    fig = charts.bars(
        daytype["DayType"],
        daytype["Load"],
        chart_title="Weekday against weekend",
        color=theme.TEAL,
        y_title="Average load (MW)",
        height=278,
        label_size=15,
        value_format=".0f",
    )
    theme.chart_panel(fig, height=278)
