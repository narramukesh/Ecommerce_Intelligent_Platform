
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error


# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "processed"
MODEL_DIR = BASE_DIR / "models"

MODEL_DIR.mkdir(parents=True, exist_ok=True)


# Load daily sales data
daily = pd.read_parquet(
    DATA_DIR / "daily_sales.parquet"
)

daily["date"] = pd.to_datetime(daily["date"])

daily = (
    daily.sort_values("date")
    .set_index("date")
)


# Feature engineering
data = daily.copy()

data["day_of_week"] = data.index.day_of_week
data["month"] = data.index.month
data["day_of_month"] = data.index.day

data["is_month_start"] = (
    data.index.is_month_start.astype(int)
)

data["is_month_end"] = (
    data.index.is_month_end.astype(int)
)

# Previous sales values
for lag in [1, 7, 14, 28]:
    data[f"lag_{lag}"] = data["revenue"].shift(lag)

# Historical rolling averages
data["rolling_mean_7"] = (
    data["revenue"].shift(1).rolling(7).mean()
)

data["rolling_mean_28"] = (
    data["revenue"].shift(1).rolling(28).mean()
)


# Select model features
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


# Remove rows without sufficient historical data
data = data.dropna(subset=FEATURES)


# Chronological train-test split
# Last 30 calendar days are reserved for testing
test_start = daily.index[-30]

train = data[data.index < test_start].copy()
test = data[data.index >= test_start].copy()

print("Training records:", len(train))
print("Testing records:", len(test))

print(
    "Test period:",
    test.index.min().date(),
    "to",
    test.index.max().date()
)


# Train Random Forest
model = RandomForestRegressor(
    n_estimators=400,
    max_depth=8,
    min_samples_leaf=3,
    random_state=42,
    n_jobs=-1
)

model.fit(
    train[FEATURES],
    train["revenue"]
)


# Predict test-period revenue
# This is a rolling one-day-ahead evaluation:
# actual previous days are available for each prediction.
predictions = np.maximum(
    model.predict(test[FEATURES]),
    0
)


# Seasonal naive baseline: same weekday, previous week
baseline_predictions = (
    daily["revenue"]
    .shift(7)
    .loc[test.index]
)


# Evaluation function
def evaluate(actual, predicted):
    mae = mean_absolute_error(actual, predicted)

    rmse = np.sqrt(
        mean_squared_error(actual, predicted)
    )

    wape = (
        np.abs(actual - predicted).sum()
        / np.abs(actual).sum()
    ) * 100

    return mae, rmse, wape


actual = test["revenue"]

rf_mae, rf_rmse, rf_wape = evaluate(
    actual, predictions
)

base_mae, base_rmse, base_wape = evaluate(
    actual, baseline_predictions
)


# Display model performance
print("\nRANDOM FOREST RESULTS")

print(f"MAE:  £{rf_mae:,.2f}")
print(f"RMSE: £{rf_rmse:,.2f}")
print(f"WAPE: {rf_wape:.2f}%")


print("\nSEASONAL NAIVE BASELINE RESULTS")

print(f"MAE:  £{base_mae:,.2f}")
print(f"RMSE: £{base_rmse:,.2f}")
print(f"WAPE: {base_wape:.2f}%")


# Save test predictions
results = pd.DataFrame({
    "date": test.index,
    "actual_revenue": actual.values,
    "random_forest_prediction": predictions,
    "seasonal_naive_prediction": baseline_predictions.values
})

results_path = DATA_DIR / "forecast_test_results.csv"

results.to_csv(
    results_path,
    index=False
)


# Save trained model
model_path = MODEL_DIR / "sales_forecast_model.joblib"

joblib.dump(
    {
        "model": model,
        "features": FEATURES
    },
    model_path
)


print("\nModel training completed!")
print("Model saved:", model_path)
print("Test results saved:", results_path)
