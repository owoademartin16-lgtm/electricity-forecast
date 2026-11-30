"""Analytics, model evaluation and forecast guidance."""

from __future__ import annotations

import numpy as np
import pandas as pd
import streamlit as st
from sklearn.model_selection import train_test_split

from . import data_loader
from . import model_utils

MODEL_RESULTS = [
    {"model": "Random Forest", "mae": 1773.91, "rmse": 4117.02, "r2": 0.9025, "best": True},
    {"model": "XGBoost", "mae": 2920.91, "rmse": 5196.01, "r2": 0.8447, "best": False},
    {"model": "CatBoost", "mae": 3897.40, "rmse": 6349.32, "r2": 0.7681, "best": False},
    {"model": "Gradient Boosting", "mae": 3814.31, "rmse": 6394.31, "r2": 0.7648, "best": False},
]

MODEL_PARAMS = {
    "Trees": "300",
    "Max depth": "15",
    "Min split": "5",
    "Min leaf": "2",
    "Random state": "42",
}


def mw(value: float, digits: int = 0) -> str:
    return f"{value:,.{digits}f} MW"


def make_features(
    year: int,
    month: int,
    day: int,
    hour: int,
    day_of_week: int,
    is_weekend: int,
    lag_1: float,
    lag_24: float,
    lag_168: float,
) -> pd.DataFrame:
    """Build the exact nine-column input the saved forest expects."""
    row = {
        "Year": int(year),
        "Month": int(month),
        "Day": int(day),
        "Hour": int(hour),
        "DayOfWeek": int(day_of_week),
        "IsWeekend": int(is_weekend),
        "Load_Lag_1": float(lag_1),
        "Load_Lag_24": float(lag_24),
        "Load_Lag_168": float(lag_168),
    }
    return pd.DataFrame([row])[data_loader.FEATURES]


def predict_load(bundle: dict, features: pd.DataFrame) -> float:
    aligned = model_utils.align(features, bundle["feature_names"])
    value = float(model_utils.predict(bundle, aligned)[0])
    return max(0.0, value)


@st.cache_data(show_spinner="Preparing holdout predictions...", max_entries=1)
def holdout_results() -> pd.DataFrame:
    """Recreate the notebook's random 80/20 split and score the holdout."""
    df = data_loader.load_data()
    bundle = model_utils.load_model()
    X = df[data_loader.FEATURES]
    y = df[data_loader.TARGET]
    _, X_test, _, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, shuffle=True
    )
    predicted = model_utils.predict(bundle, X_test)
    return pd.DataFrame(
        {
            "Actual": np.asarray(y_test, dtype=float),
            "Predicted": predicted,
            "Residual": predicted - np.asarray(y_test, dtype=float),
            "Month": np.asarray(X_test["Month"], dtype=int),
            "IsWeekend": np.asarray(X_test["IsWeekend"], dtype=int),
            "Hour": np.asarray(X_test["Hour"], dtype=int),
        }
    )


def guidance(prediction: float, features: pd.DataFrame, df: pd.DataFrame) -> dict:
    """Turn a point forecast and the entered lags into operating guidance."""
    p50 = float(df[data_loader.TARGET].median())
    p95 = float(df[data_loader.TARGET].quantile(0.95))
    p05 = float(df[data_loader.TARGET].quantile(0.05))

    if prediction >= p95:
        level = "high"
        band = "High load"
        headline = "Prepare a tight supply window"
    elif prediction >= p50:
        level = "watch"
        band = "Elevated load"
        headline = "Keep a close operational watch"
    else:
        level = "low"
        band = "Standard load"
        headline = "Hold the standard operating plan"

    lag_1 = float(features["Load_Lag_1"].iloc[0])
    lag_24 = float(features["Load_Lag_24"].iloc[0])
    hour = int(features["Hour"].iloc[0])
    month = int(features["Month"].iloc[0])
    weekend = int(features["IsWeekend"].iloc[0])

    flags = []
    if lag_1 >= p95:
        flags.append("Recent load near peak")
    if lag_24 <= p05:
        flags.append("Previous day unusually low")
    if 17 <= hour <= 19:
        flags.append("Evening peak window")
    if month == 1:
        flags.append("January high-season month")
    if weekend:
        flags.append("Weekend profile")

    if level == "high":
        actions = [
            "Bring forward dispatchable capacity and confirm transfer availability.",
            "Run a demand response check with the largest flexible users.",
            "Compare the first two actual hours with this forecast and adjust.",
        ]
    elif level == "watch":
        actions = [
            "Check the hour-ahead forecast against this estimate before dispatch.",
            "Confirm scheduled generation covers the upper part of the range.",
            "Flag this day for a next-day model review.",
        ]
    else:
        actions = [
            "Keep the current merit order and routine reserve cover.",
            "Use the forecast as a planning input, not as a dispatch instruction.",
            "Review only if the first actual hours drift by more than 10 percent.",
        ]

    return {
        "level": level,
        "band": band,
        "headline": headline,
        "flags": flags[:4] or ["No unusual input flags"],
        "actions": actions,
        "caveat": (
            "This is a point estimate from a randomly split holdout. "
            "It is not a probability interval or an out-of-time backtest."
        ),
    }
