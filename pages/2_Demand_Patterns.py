"""Demand Patterns: 24-hour demand and peak tracker."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from utils import analysis, charts, data_loader, theme  # noqa: E402

period = data_loader.period_slicer()
df = data_loader.filter_period(data_loader.load_data(), period)

hourly = data_loader.hourly_means(df)
dow = data_loader.weekday_means(df)
daytype = data_loader.daytype_means(df)

peak_hour = hourly.loc[hourly["Load"].idxmax()]
weekday = float(daytype.loc[daytype["DayType"] == "Weekday", "Load"].iloc[0])
weekend = float(daytype.loc[daytype["DayType"] == "Weekend", "Load"].iloc[0])

daypart_edges = [
    (0, 5, "Night"),
    (6, 11, "Morning"),
    (12, 17, "Afternoon"),
    (18, 23, "Evening"),
]
daypart_rows = []
for start, end, label in daypart_edges:
    part = df[df["Hour"].between(start, end)]
    daypart_rows.append({"Daypart": label, "Load": float(part[data_loader.TARGET].mean())})
dayparts = (
    pd.DataFrame(daypart_rows)
    .set_index("Daypart")
    .reindex([x[2] for x in daypart_edges])
    .reset_index()
)

theme.header(
    "24-Hour Demand &amp; <em>Peak Tracker</em>.",
    "The load series has a repeatable shape: an overnight trough, a morning ramp, "
    "a midday dip and a clear evening peak.",
    pills=[
        f"<b>{peak_hour['HourLabel']}</b> peak hour",
        f"<b>{analysis.mw(weekday - weekend)}</b> weekday premium",
        "24 hour profile",
    ],
    snapshot_rows=data_loader.snapshot_rows(df),
)

c1, c2 = st.columns(2, gap="medium")
with c1:
    fig = charts.bars(
        hourly["HourLabel"],
        hourly["Load"],
        chart_title="Average demand by hour of day",
        color=theme.COPPER,
        y_title="Average load (MW)",
        height=282,
        label_size=15,
        value_format=".0f",
    )
    fig.update_xaxes(tickangle=-45)
    theme.chart_panel(fig, height=282)
with c2:
    fig = charts.bars(
        dow["DayName"],
        dow["Load"],
        chart_title="Average load by day of week",
        color=theme.TEAL,
        y_title="Average load (MW)",
        height=282,
        label_size=15,
        value_format=".0f",
    )
    fig.update_xaxes(tickangle=-30)
    theme.chart_panel(fig, height=282)

c3, c4 = st.columns(2, gap="medium")
with c3:
    fig = charts.bars(
        daytype["DayType"],
        daytype["Load"],
        chart_title="Weekday against weekend",
        color=theme.BLUE,
        y_title="Average load (MW)",
        height=282,
        label_size=15,
        value_format=".0f",
    )
    theme.chart_panel(fig, height=282)
with c4:
    fig = charts.bars(
        dayparts["Daypart"],
        dayparts["Load"],
        chart_title="Average load by daypart",
        color=theme.ROSE,
        y_title="Average load (MW)",
        height=282,
        label_size=15,
        value_format=".0f",
    )
    theme.chart_panel(fig, height=282)
