
from pathlib import Path
import pandas as pd

# Locate project folders
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "processed"

# Load cleaned sales data
sales = pd.read_parquet(
    DATA_DIR / "cleaned_sales.parquet"
)

# Convert transaction datetime into calendar dates
sales["sale_date"] = sales["invoicedate"].dt.normalize()

# Calculate revenue for each recorded day
daily_revenue = (
    sales.groupby("sale_date")["revenue"]
    .sum()
)

# Create a continuous calendar
all_dates = pd.date_range(
    start=daily_revenue.index.min(),
    end=daily_revenue.index.max(),
    freq="D"
)

# Include dates without transactions as zero-sales days
daily_sales = (
    daily_revenue
    .reindex(all_dates, fill_value=0)
    .rename("revenue")
    .to_frame()
)

daily_sales.index.name = "date"
daily_sales = daily_sales.reset_index()

# Create date-related features
daily_sales["day_of_week"] = (
    daily_sales["date"].dt.day_of_week
)

daily_sales["day_name"] = (
    daily_sales["date"].dt.day_name()
)

daily_sales["month"] = (
    daily_sales["date"].dt.month
)

daily_sales["day_of_month"] = (
    daily_sales["date"].dt.day
)

daily_sales["is_weekend"] = (
    daily_sales["day_of_week"] >= 5
).astype(int)

# Save prepared dataset
output_path = DATA_DIR / "daily_sales.parquet"

daily_sales.to_parquet(
    output_path,
    index=False
)

# Display results
print("Daily sales dataset prepared successfully!")
print("Shape:", daily_sales.shape)

print("\nTotal revenue:")
print(round(daily_sales["revenue"].sum(), 2))

print("\nZero-sales days:")
print((daily_sales["revenue"] == 0).sum())

print("\nPrepared columns:")
print(daily_sales.columns.tolist())

print("\nFirst 10 records:")
print(daily_sales.head(10).to_string(index=False))

print("\nSaved to:", output_path)
