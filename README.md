# Electricity Forecast Analytics

A Streamlit dashboard that brings the electricity demand EDA and the saved Random Forest model into one place.

## Run

```bash
pip install -r requirements.txt
git lfs pull
streamlit run app.py --server.port 8502
```

The model is tracked with Git LFS. If the joblib file is still a pointer, run `git lfs pull` before starting the app.

## Data and model assets

- `monthly_hourly_load_values_2026.csv`: ENTSO-E hourly load values, January to June 2026.
- `electricity_rf_model.joblib`: 300-tree Random Forest, loaded from the Git LFS asset in the repository root.
- `Electricity Forecast.ipynb`: original model development notebook.

After cleaning, the modelling frame has 157,434 hourly rows across 37 areas. The model uses Year, Month, Day, Hour, DayOfWeek, IsWeekend, and 1, 24, and 168 hour load lags.

The reported metrics come from a random 80/20 holdout of 31,487 rows: MAE 1,773.91 MW, RMSE 4,117.02 MW, and R2 0.9025. This is holdout fit, not an out-of-time backtest.

## Dashboard pages

- Overview: headline KPIs, half-year trend, monthly seasonality, hourly profile and weekday effect.
- Demand Patterns: hour, weekday, day type and daypart views.
- Load Signals: model importance, correlations and load distribution.
- Model Review: model comparison, holdout fit and residual spread.
- ML Testing: enter a scenario and score it with the saved model.

A sidebar period slicer filters the analysis pages by month, weekday, weekend, or daypart. ML Testing keeps its own date and load inputs.

## Notes

The dashboard is styled for a clean white workspace with a light gray sidebar. The project level `.streamlit/config.toml` keeps the Streamlit shell light so page switches do not flash dark.
