
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from sklearn.ensemble import RandomForestRegressor


# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "processed"
MODEL_DIR = BASE_DIR / "models"

MODEL_DIR.mkdir(parents=True, exist_ok=True)


# Load historical daily sales
daily = pd.read_parquet(
    DATA_DIR / "daily_sales.parquet"
)

daily["date"] = pd.to_datetime(daily["date"])

daily = (
    daily.sort_values("date")
    .set_index("date")
)

history = daily["revenue"].astype(float).copy()


# Feature columns
FEATURES = [
    "day_of_week",
    "month",
    "day_of_month",
    "is_month_start",
    "is_month_end",
    "lag_1",
    "lag_7",
    "lag_14",
    "lag_28",
    "rolling_mean_7",
    "rolling_mean_28"
]


# Prepare training features
data = pd.DataFrame(index=history.index)

data["day_of_week"] = data.index.day_of_week
data["month"] = data.index.month
data["day_of_month"] = data.index.day

data["is_month_start"] = (
    data.index.is_month_start.astype(int)
)

data["is_month_end"] = (
    data.index.is_month_end.astype(int)
)

for lag in [1, 7, 14, 28]:
    data[f"lag_{lag}"] = history.shift(lag)

data["rolling_mean_7"] = (
    history.shift(1).rolling(7).mean()
)

data["rolling_mean_28"] = (
    history.shift(1).rolling(28).mean()
)

data["revenue"] = history

training_data = data.dropna(
    subset=FEATURES + ["revenue"]
)


# Train final model on all historical observations
model = RandomForestRegressor(
    n_estimators=400,
    max_depth=8,
    min_samples_leaf=3,
    random_state=42,
    n_jobs=-1
)

model.fit(
    training_data[FEATURES],
    training_data["revenue"]
)

print("Final model trained successfully!")
print("Training records:", len(training_data))


# Generate recursive 30-day forecast

forecast_days = 30
forecast_results = []

for _ in range(forecast_days):

    # Next calendar date
    forecast_date = (
        history.index[-1] + pd.Timedelta(days=1)
    )

    # Prepare features for the next prediction
    feature_row = pd.DataFrame(
        [{
            "day_of_week": forecast_date.day_of_week,
            "month": forecast_date.month,
            "day_of_month": forecast_date.day,
            "is_month_start": int(forecast_date.is_month_start),
            "is_month_end": int(forecast_date.is_month_end),
            "lag_1": history.iloc[-1],
            "lag_7": history.iloc[-7],
            "lag_14": history.iloc[-14],
            "lag_28": history.iloc[-28],
            "rolling_mean_7": history.iloc[-7:].mean(),
            "rolling_mean_28": history.iloc[-28:].mean()
        }],
        columns=FEATURES
    )

    # Apply the observed Saturday closure rule
    if forecast_date.day_of_week == 5:
        predicted_revenue = 0.0
    else:
        predicted_revenue = float(
            model.predict(feature_row)[0]
        )

        predicted_revenue = max(
            predicted_revenue, 0.0
        )

    # Store prediction INSIDE the loop
    forecast_results.append({
        "date": forecast_date,
        "predicted_revenue": predicted_revenue
    })

    # Add prediction to history for the next day's features
    history.loc[forecast_date] = predicted_revenue


# Create forecast DataFrame with explicit columns
forecast_df = pd.DataFrame(
    forecast_results,
    columns=["date", "predicted_revenue"]
)

# Validate forecast before saving
if len(forecast_df) != 30:
    raise ValueError(
        f"Expected 30 predictions, got {len(forecast_df)}"
    )

if forecast_df.isna().any().any():
    raise ValueError("Forecast contains missing values.")

# Save forecast
forecast_path = DATA_DIR / "future_sales_forecast.csv"

forecast_df.to_csv(
    forecast_path,
    index=False
)

# Save final trained model
model_path = MODEL_DIR / "sales_forecast_model_final.joblib"

joblib.dump(
    {
        "model": model,
        "features": FEATURES
    },
    model_path
)

# Display forecast summary
print("\n30-DAY REVENUE FORECAST")

print("Forecast records:", len(forecast_df))

print(
    "Start date:",
    forecast_df["date"].min().date()
)

print(
    "End date:",
    forecast_df["date"].max().date()
)

print(
    "Total predicted revenue:",
    round(forecast_df["predicted_revenue"].sum(), 2)
)

print(
    "Average daily predicted revenue:",
    round(forecast_df["predicted_revenue"].mean(), 2)
)

print("\nSaturday predictions:")

print(
    forecast_df[
        forecast_df["date"].dt.day_of_week == 5
    ].to_string(index=False)
)

print("\nFirst 10 predictions:")
print(forecast_df.head(10).to_string(index=False))

print("\nForecast saved:", forecast_path)
print("Final model saved:", model_path)
