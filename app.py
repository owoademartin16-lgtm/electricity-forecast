"""Electricity Load Forecast — minimal single-prediction Streamlit app."""

from pathlib import Path

import joblib
import pandas as pd
import streamlit as st

BASE_DIR = Path(__file__).parent
MODEL_CANDIDATES = [
    BASE_DIR / "electricity_rf_model.joblib",
    Path(r"C:\Users\hp\electricity_rf_model.joblib"),
]
CSV_CANDIDATES = [
    BASE_DIR / "monthly_hourly_load_values_2026.csv",
    Path(r"C:\Users\hp\monthly_hourly_load_values_2026.csv"),
]
FEATURES = ["Year", "Month", "Day", "Hour", "DayOfWeek",
            "IsWeekend", "Load_Lag_1", "Load_Lag_24", "Load_Lag_168"]
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday",
        "Friday", "Saturday", "Sunday"]
MONTHS = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]
HOUR_LABELS = (["12 AM"] + [f"{h} AM" for h in range(1, 12)]
               + ["12 PM"] + [f"{h} PM" for h in range(1, 12)])
HOUR_TO_INT = {label: i for i, label in enumerate(HOUR_LABELS)}


@st.cache_resource
def load_assets():
    for path in MODEL_CANDIDATES:
        if not path.exists():
            continue
        try:
            payload = joblib.load(path)
        except Exception:
            continue
        if isinstance(payload, dict) and "model" in payload:
            return payload["model"]
        return payload
    raise FileNotFoundError("electricity_rf_model.joblib not found.")


@st.cache_data
def load_history():
    """Hourly mean zonal load for silent lag lookup."""
    for path in CSV_CANDIDATES:
        if not path.exists():
            continue
        try:
            df = pd.read_csv(path, sep="\t", usecols=["DateUTC", "Value_ScaleTo100"])
        except Exception:
            continue
        df["ds"] = pd.to_datetime(df["DateUTC"], dayfirst=True, errors="coerce")
        df = df.dropna(subset=["ds"])
        hist = (df.groupby("ds", as_index=False)["Value_ScaleTo100"]
                  .mean().rename(columns={"Value_ScaleTo100": "load_mw"})
                  .sort_values("ds"))
        if len(hist) >= 200:
            return hist
    return pd.DataFrame(columns=["ds", "load_mw"])


def lag_for(history, ts, delta):
    ref = ts - delta
    hit = history.loc[history["ds"] == ref, "load_mw"]
    if len(hit):
        return float(hit.iloc[0])
    same_hour = history.loc[history["ds"].dt.hour == ts.hour, "load_mw"]
    if len(same_hour):
        return float(same_hour.mean())
    return 9000.0


def main():
    st.set_page_config(page_title="Electricity Load Forecast", page_icon="⚡")

    try:
        model = load_assets()
    except FileNotFoundError:
        st.error("Model file not found. Place 'electricity_rf_model.joblib' "
                 "beside this script.")
        st.stop()
    except Exception:
        st.error("Could not load the model. Check the model file and try again.")
        st.stop()

    try:
        history = load_history()
    except Exception:
        history = pd.DataFrame(columns=["ds", "load_mw"])

    st.title("Electricity Load Forecast")
    st.write("Predict electricity demand using historical load and time-based patterns.")

    with st.sidebar:
        st.header("Inputs")
        year = st.number_input("Year", 2020, 2030, 2026, 1)
        month_name = st.selectbox("Month", MONTHS, index=6)
        month = MONTHS.index(month_name) + 1
        day = st.number_input("Day", 1, 31, 1, 1)
        hour_label = st.selectbox("Hour", HOUR_LABELS, index=14)
        hour = HOUR_TO_INT[hour_label]
        day_name = st.selectbox("Day of Week", DAYS, index=2)
        day_type = st.selectbox("Weekend/Weekday", ["Weekday", "Weekend"])

    with st.expander("Advanced: lag values (auto-filled, editable)"):
        try:
            ts_preview = pd.Timestamp(int(year), int(month), int(day), int(hour))
            auto1 = lag_for(history, ts_preview, pd.Timedelta(hours=1))
            auto24 = lag_for(history, ts_preview, pd.Timedelta(hours=24))
            auto168 = lag_for(history, ts_preview, pd.Timedelta(days=7))
        except Exception:
            auto1, auto24, auto168 = 9000.0, 9000.0, 9000.0
        lag1 = st.number_input("Load_Lag_1 (MW)", value=float(auto1), format="%.1f")
        lag24 = st.number_input("Load_Lag_24 (MW)", value=float(auto24), format="%.1f")
        lag168 = st.number_input("Load_Lag_168 (MW)", value=float(auto168), format="%.1f")

    if st.button("Predict Load", type="primary"):
        try:
            ts = pd.Timestamp(int(year), int(month), int(day), int(hour))
        except Exception:
            st.error("Invalid date. Check the Year, Month, Day and Hour values.")
            st.stop()
        try:
            row = pd.DataFrame([{
                "Year": int(year), "Month": int(month), "Day": int(day),
                "Hour": int(hour), "DayOfWeek": DAYS.index(day_name),
                "IsWeekend": 1 if day_type == "Weekend" else 0,
                "Load_Lag_1": float(lag1),
                "Load_Lag_24": float(lag24),
                "Load_Lag_168": float(lag168),
            }])[FEATURES]
            pred = max(0.0, float(model.predict(row)[0]))
        except Exception:
            st.error("Could not compute the prediction. Check the inputs and try again.")
        else:
            st.metric("Predicted Electricity Load", f"{pred:,.0f} MW")


if __name__ == "__main__":
    main()
