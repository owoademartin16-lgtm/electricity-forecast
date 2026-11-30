I built an electricity forecast model to predict hourly load, then turned the work into one Streamlit dashboard that carries both the EDA and the model story.

The data came from ENTSO-E monthly hourly load values for January to June 2026. After cleaning, I had 157,434 hourly records across 37 areas. I parsed day-first dates, removed zero and duplicate rows, and built the target from Value_ScaleTo100.

EDA came first. I checked the half-year trend, monthly seasonality, the 24-hour demand curve, weekday versus weekend behaviour, and four dayparts. That work showed a repeatable shape: an overnight trough, a morning ramp, a midday dip, and a clear evening peak.

For modelling, I used nine features: Year, Month, Day, Hour, DayOfWeek, IsWeekend, and lags at 1, 24, and 168 hours. The saved Random Forest uses 300 trees with max depth 15. On a random 80/20 holdout of 31,487 rows, it reached MAE 1,773.91 MW, RMSE 4,117.02 MW, and R2 0.9025. I kept the framing honest: this is holdout fit, not an out-of-time backtest.

Then I brought everything into one dashboard with five sections:

- Overview for the headline trend and KPIs
- Demand Patterns for hourly, weekday, day type and daypart views
- Load Signals for feature importance and correlations
- Model Review for model comparison, holdout fit and residuals
- ML Testing for scoring a new date, hour and recent load readings

A period slicer lets you filter by month, weekday, weekend or daypart, so the analysis and the model view stay connected.

Building this taught me that a model is only as useful as the story around it. EDA explains the shape, the model quantifies it, and the dashboard makes both easy to interrogate in one place.

#DataScience #MachineLearning #ElectricityForecasting #Streamlit #EDA #RandomForest #PortfolioProject
