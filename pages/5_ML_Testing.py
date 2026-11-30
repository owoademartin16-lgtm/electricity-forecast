"""ML Testing: score a hypothetical load scenario with the saved model."""

from __future__ import annotations

import html
import sys
from datetime import date
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from utils import analysis, data_loader, model_utils, theme  # noqa: E402

df = data_loader.load_data()
median_load = float(df[data_loader.TARGET].median())

try:
    bundle = model_utils.load_model()
    model_error = None
except Exception as exc:  # pragma: no cover - model is a required asset
    bundle = None
    model_error = str(exc)

theme.header(
    "Test the <em>forecast</em>.",
    "Set a date, an hour and three recent load readings. The saved Random Forest returns "
    "a point forecast in MW, followed by practical operating guidance.",
    pills=[
        "<b>9</b> numeric inputs",
        "<b>300</b> trees",
        f"<b>{analysis.mw(median_load)}</b> portfolio median",
        "Point forecast in MW",
    ],
    snapshot_rows=data_loader.snapshot_rows(df),
)

if model_error:
    st.error("The saved model could not be loaded.")
    st.caption(model_error)
    theme.footer("ML Testing · model unavailable")
    st.stop()

with st.form("load_forecast_test", border=True):
    st.html(
        """
        <div class="ef-form-head">Scenario details</div>
        <div class="ef-form-caption">
          Choose an hour in the first half of 2026 and provide the three lag readings in MW.
          The calendar inputs are derived automatically.
        </div>
        """
    )
    c1, c2 = st.columns(2, gap="medium")
    with c1:
        scenario_date = st.date_input(
            "Forecast date",
            value=date(2026, 3, 18),
            min_value=date(2026, 1, 1),
            max_value=date(2026, 6, 30),
        )
    with c2:
        hour = st.number_input("Hour", min_value=0, max_value=23, value=14, step=1)

    c3, c4, c5 = st.columns(3, gap="medium")
    with c3:
        lag_1 = st.number_input(
            "Lag 1h (MW)", min_value=0.0, max_value=200_000.0,
            value=9_050.0, step=10.0, format="%.1f",
            help="Load reading from one hour earlier",
        )
    with c4:
        lag_24 = st.number_input(
            "Lag 24h (MW)", min_value=0.0, max_value=200_000.0,
            value=9_050.0, step=10.0, format="%.1f",
            help="Load reading from the same hour yesterday",
        )
    with c5:
        lag_168 = st.number_input(
            "Lag 168h (MW)", min_value=0.0, max_value=200_000.0,
            value=9_050.0, step=10.0, format="%.1f",
            help="Load reading from the same hour one week earlier",
        )

    submitted = st.form_submit_button(
        "Forecast load", type="primary", use_container_width=True
    )

if not submitted:
    st.html(
        """
        <div class="ef-empty">
          <div class="ef-empty-mark">◎</div>
          <div class="ef-empty-head">No forecast yet</div>
          <div class="ef-empty-copy">
            Set the scenario above, then run the saved model to see the load estimate and guidance.
          </div>
        </div>
        """
    )
    theme.note(
        "The source example used inconsistent calendar flags, so this form derives "
        "DayOfWeek and IsWeekend from the selected date."
    )
    theme.footer("ML Testing · saved Random Forest")
    st.stop()

day_of_week = int(scenario_date.weekday())
is_weekend = int(day_of_week >= 5)
features = analysis.make_features(
    scenario_date.year,
    scenario_date.month,
    scenario_date.day,
    int(hour),
    day_of_week,
    is_weekend,
    lag_1,
    lag_24,
    lag_168,
)
prediction = analysis.predict_load(bundle, features)
guidance = analysis.guidance(prediction, features, df)
tone = "warm" if guidance["level"] == "high" else ""

st.html(theme.chips([
    (f"YEAR {scenario_date.year}", "dark"),
    (f"MONTH {scenario_date.month}", "yellow"),
    (f"DAY {scenario_date.day}", "teal"),
    (f"HOUR {int(hour):02d}", "dark"),
    (f"DAY OF WEEK {day_of_week}", "teal"),
    (f"WEEKEND {is_weekend}", "yellow"),
]))

st.html(
    f"""
    <div class="ef-result {tone}">
      <div class="ef-result-top">
        <span class="ef-kicker">Model result</span>
        <span class="ef-badge">{html.escape(guidance['band'])}</span>
      </div>
      <div class="ef-score">{prediction:,.0f} MW</div>
      <div class="ef-score-caption">predicted zonal load</div>
      <div class="ef-result-meta">
        <div><span>Scenario</span><b>{scenario_date:%d %b %Y}, {int(hour):02d}:00</b></div>
        <div><span>Portfolio median</span><b>{median_load:,.0f} MW</b></div>
        <div><span>Model</span><b>Random Forest</b></div>
      </div>
      <div class="ef-result-foot">
        Point estimate from the saved model. No probability interval.
      </div>
    </div>
    """
)

flags = "".join(
    f'<span class="ef-flag">{html.escape(flag)}</span>' for flag in guidance["flags"]
)
actions = "".join(
    f"<li>{html.escape(action)}</li>" for action in guidance["actions"]
)
st.html(
    f"""
    <div class="ef-advice {guidance['level']}">
      <div class="ef-advice-top">
        <span class="ef-advice-kicker">Operating guidance</span>
        <div class="ef-flags">{flags}</div>
      </div>
      <h4>{html.escape(guidance['headline'])}</h4>
      <ul>{actions}</ul>
      <div class="ef-caveat">{html.escape(guidance['caveat'])}</div>
    </div>
    """
)
theme.footer("ML Testing · forecast guidance")
