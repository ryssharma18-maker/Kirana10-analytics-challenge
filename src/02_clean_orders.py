import pandas as pd
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

# Load original orders
orders = pd.read_csv(RAW_DIR / "orders.csv")

print("Original rows:", len(orders))

# Step 1: Remove exact duplicate rows
orders = orders.drop_duplicates()

print("After duplicate removal:", len(orders))

# Step 2: Remove QA accounts
orders = orders[~orders["customer_id"].astype(str).str.startswith("QA")]

print("After QA removal:", len(orders))

# Step 3: Remove lab store
orders = orders[orders["store_id"] != "S000"]

print("After S000 removal:", len(orders))

# Step 4: Convert UTC timestamp to IST
orders["order_ts_utc"] = pd.to_datetime(
    orders["order_ts_utc"], utc=True
)

orders["order_ts_ist"] = (
    orders["order_ts_utc"].dt.tz_convert("Asia/Kolkata")
)
#step 4b: restrict analysis to april-november 2026

start_date = pd.Timestamp("2026-04-01", tz="Asia/Kolkata")
end_date = pd.Timestamp("2026-12-01", tz="Asia/Kolkata")

orders = orders[
    (orders["order_ts_ist"] >= start_date) &
    (orders["order_ts_ist"] < end_date)
].copy()

print("After date filtering:", len(orders))

# Step 5: Keep delivered orders
delivered = orders[
    orders["status"].str.lower() == "delivered"
].copy()

# Step 6: Save cleaned data
output_path = PROCESSED_DIR / "clean_delivered_orders.csv"
delivered.to_csv(output_path, index=False)

print("\nCLEANING COMPLETED")
print("Clean delivered orders:", len(delivered))
print("Saved to:", output_path)