"""Load and prepare the ENTSO-E hourly load data.

The preparation reproduces the analysis pipeline exactly: day-first date
parsing, zero removal, duplicate removal, then one-, 24- and 168-hour lags on
the existing row order.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
DATA_CANDIDATES = (
    ROOT / "monthly_hourly_load_values_2026.csv",
    ROOT / "data" / "monthly_hourly_load_values_2026.csv",
)
DATA_PATH = next((p for p in DATA_CANDIDATES if p.exists()), DATA_CANDIDATES[-1])
SOURCE_URL = (
    "https://eepublicdownloads.blob.core.windows.net/public-cdn-container/"
    "clean-documents/Publications/Statistics/2026/monthly_hourly_load_values_2026.csv"
)

TARGET = "Value_ScaleTo100"
FEATURES = [
    "Year",
    "Month",
    "Day",
    "Hour",
    "DayOfWeek",
    "IsWeekend",
    "Load_Lag_1",
    "Load_Lag_24",
    "Load_Lag_168",
]

MONTH_NAMES = [
    "", "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
]
DAY_NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
DAYPART_RANGES = {
    "Night": (0, 5),
    "Morning": (6, 11),
    "Afternoon": (12, 17),
    "Evening": (18, 23),
}
PERIOD_OPTIONS = [
    "All periods",
    *MONTH_NAMES[1:7],
    "Weekday",
    "Weekend",
    *DAYPART_RANGES,
]


@st.cache_data(show_spinner=False)
def load_raw() -> pd.DataFrame:
    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Hourly load file not found: {DATA_PATH}. Download it from {SOURCE_URL}"
        )
    raw = pd.read_csv(DATA_PATH, sep="\t", encoding="utf-8-sig")
    raw["DateTime"] = pd.to_datetime(raw["DateUTC"], dayfirst=True)
    return raw


@st.cache_data(show_spinner=False)
def load_data() -> pd.DataFrame:
    """Return the cleaned 157,434-row modelling frame with display bands."""
    raw = load_raw()[["DateTime", TARGET]].copy()

    df = raw.copy()
    df["Year"] = df["DateTime"].dt.year.astype(int)
    df["Month"] = df["DateTime"].dt.month.astype(int)
    df["Day"] = df["DateTime"].dt.day.astype(int)
    df["Hour"] = df["DateTime"].dt.hour.astype(int)
    df["DayOfWeek"] = df["DateTime"].dt.dayofweek.astype(int)
    df["IsWeekend"] = (df["DayOfWeek"] >= 5).astype(int)

    df = df[df[TARGET] != 0].copy()
    df = df.drop_duplicates().reset_index(drop=True)

    df["Load_Lag_1"] = df[TARGET].shift(1)
    df["Load_Lag_24"] = df[TARGET].shift(24)
    df["Load_Lag_168"] = df[TARGET].shift(168)
    df = df.dropna(subset=["Load_Lag_168"]).reset_index(drop=True)

    df["Load"] = df[TARGET]
    df["MonthName"] = df["Month"].map(lambda m: MONTH_NAMES[m] if 1 <= m <= 12 else "")
    df["DayName"] = df["DayOfWeek"].map(lambda d: DAY_NAMES[d] if 0 <= d <= 6 else "")
    df["DayType"] = np.where(df["IsWeekend"] == 1, "Weekend", "Weekday")
    df["HourLabel"] = df["Hour"].map(lambda h: f"{h:02d}:00")
    return df


def snapshot_rows(df: pd.DataFrame) -> list[tuple[str, str]]:
    countries = 0
    try:
        countries = load_raw()["CountryCode"].nunique()
    except Exception:
        pass
    return [
        ("Load records", f"{len(df):,}"),
        ("Average load", f"{df[TARGET].mean():,.0f} MW"),
        ("Peak load", f"{df[TARGET].max():,.0f} MW"),
        ("Areas", f"{countries}"),
        ("Coverage", "Jan to Jun 2026"),
    ]


def period_slicer() -> str:
    """Render the sidebar dropdown and return the selected period."""
    with st.sidebar:
        st.html('<div class="ef-side-label">Slicer</div>')
        return str(
            st.selectbox(
                "Period slicer",
                options=PERIOD_OPTIONS,
                index=0,
                help="Filter every chart and KPI to the selected period.",
            )
        )


def filter_period(df: pd.DataFrame, period: str) -> pd.DataFrame:
    """Apply the sidebar period selection to a modelling or holdout frame."""
    if period == "All periods":
        return df
    if period in MONTH_NAMES[1:7]:
        return df[df["Month"] == MONTH_NAMES.index(period)].copy()
    if period == "Weekday":
        return df[df["IsWeekend"] == 0].copy()
    if period == "Weekend":
        return df[df["IsWeekend"] == 1].copy()
    if period in DAYPART_RANGES:
        start, end = DAYPART_RANGES[period]
        return df[df["Hour"].between(start, end)].copy()
    return df


def hourly_means(df: pd.DataFrame) -> pd.DataFrame:
    out = df.groupby("Hour", as_index=False)["Load"].mean()
    out["HourLabel"] = out["Hour"].map(lambda h: f"{h:02d}:00")
    return out.sort_values("Hour")


def daily_means(df: pd.DataFrame) -> pd.DataFrame:
    out = df.groupby(df["DateTime"].dt.floor("D"), as_index=False)["Load"].mean()
    out.columns = ["Date", "Load"]
    return out.sort_values("Date")


def daytype_means(df: pd.DataFrame) -> pd.DataFrame:
    order = ["Weekday", "Weekend"]
    return (
        df.groupby("DayType", as_index=False)["Load"]
        .mean()
        .set_index("DayType")
        .reindex(order)
        .reset_index()
    )


def weekday_means(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby(["DayOfWeek", "DayName"], as_index=False)["Load"]
        .mean()
        .sort_values("DayOfWeek")
    )


def monthly_means(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby(["Month", "MonthName"], as_index=False)["Load"]
        .mean()
        .sort_values("Month")
    )


def absolute_correlations(df: pd.DataFrame) -> pd.DataFrame:
    cols = ["Month", "Day", "Hour", "DayOfWeek", "IsWeekend"] + [
        "Load_Lag_1", "Load_Lag_24", "Load_Lag_168"
    ]
    corr = df[cols + ["Load"]].corr()["Load"].drop("Load").abs()
    return (
        corr.rename("Correlation").reset_index()
        .rename(columns={"index": "Feature"})
        .sort_values("Correlation", ascending=False)
    )
