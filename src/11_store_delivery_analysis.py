import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "data" / "processed" / "clean_financial_orders.csv"
OUTPUT_DIR = BASE_DIR / "output"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

columns = [
    "order_id", "store_id", "order_ts_utc",
    "promised_minutes", "delivered_minutes"
]

parts = []

for chunk in pd.read_csv(DATA_FILE, usecols=columns, chunksize=50000):
    chunk["order_ts_utc"] = pd.to_datetime(
        chunk["order_ts_utc"], utc=True
    )
    chunk["order_ts_ist"] = chunk["order_ts_utc"].dt.tz_convert(
        "Asia/Kolkata"
    )
    parts.append(chunk)

df = pd.concat(parts, ignore_index=True)

df["late"] = (
    df["delivered_minutes"] >
    df["promised_minutes"] + 5
)

# November store-level late shares
nov = df[
    (df["order_ts_ist"] >= pd.Timestamp("2026-11-01", tz="Asia/Kolkata"))
    &
    (df["order_ts_ist"] < pd.Timestamp("2026-12-01", tz="Asia/Kolkata"))
].copy()

store_summary = (
    nov.groupby("store_id")
    .agg(
        orders=("order_id", "nunique"),
        late_orders=("late", "sum")
    )
    .reset_index()
)

store_summary["late_share_pct"] = (
    store_summary["late_orders"] / store_summary["orders"] * 100
)

store_summary = store_summary.sort_values(
    "late_share_pct", ascending=False
)

# Select the store with the highest November late share
worst_store = store_summary.iloc[0]["store_id"]

# Calculate Monday-start weekly late share for that store
df["week_start"] = (
    df["order_ts_ist"].dt.normalize()
    - pd.to_timedelta(df["order_ts_ist"].dt.weekday, unit="D")
)

weekly = df[df["store_id"] == worst_store].groupby(
    "week_start"
).agg(
    orders=("order_id", "nunique"),
    late_orders=("late", "sum")
).reset_index()

weekly["late_share_pct"] = (
    weekly["late_orders"] / weekly["orders"] * 100
)

# Find first week above 25%
crossings = weekly[weekly["late_share_pct"] > 25].sort_values(
    "week_start"
)

store_summary.to_csv(
    OUTPUT_DIR / "november_store_late_rates.csv",
    index=False
)

weekly.to_csv(
    OUTPUT_DIR / "worst_store_weekly_late_rates.csv",
    index=False
)

print("\nA6: NOVEMBER STORE LATE-DELIVERY RATES")
print(store_summary.round(2).to_string(index=False))

print("\nWORST STORE:", worst_store)

print("\nWEEKLY LATE SHARES FOR WORST STORE")
print(weekly.round(2).to_string(index=False))

if not crossings.empty:
    first = crossings.iloc[0]
    print("\nFIRST WEEK ABOVE 25%:")
    print("Store:", worst_store)
    print("Monday:", first["week_start"].strftime("%Y-%m-%d"))
    print("Late share:", round(first["late_share_pct"], 2), "%")
else:
    print("\nNo week exceeded 25%.")

print("\nFiles saved:", OUTPUT_DIR)
