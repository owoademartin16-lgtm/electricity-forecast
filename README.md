# Electricity Load Forecasting

This project uses hourly electricity load data from ENTSO-E to forecast electricity demand. I performed data cleaning and feature engineering, creating time-based features and historical load lags to capture daily and weekly consumption patterns.

The project includes exploratory data analysis, machine learning model development, and evaluation, with the goal of building a model that can predict future electricity demand based on historical patterns.

## Files

- `Electricity Forecast.ipynb` — data cleaning, EDA, feature engineering, model training and evaluation
- `app.py` — minimal Streamlit app for single-hour load prediction
- `electricity_rf_model.joblib` — trained Random Forest model (tracked with Git LFS)
- `monthly_domestic_values_2026.csv` — hourly load history used for lag lookup

## How to run

```bash
pip install -r requirements.txt
streamlit run app.py
```
