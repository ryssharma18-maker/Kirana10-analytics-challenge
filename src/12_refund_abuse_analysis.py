import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
RAW = BASE_DIR / "data" / "raw"
OUTPUT = BASE_DIR / "output"

OUTPUT.mkdir(parents=True, exist_ok=True)

# Load source datasets
orders = pd.read_csv(
    RAW / "orders.csv",
    usecols=["order_id", "customer_id", "rider_id", "store_id"]
)

refunds = pd.read_csv(
    RAW / "refunds.csv"
)

customers = pd.read_csv(
    RAW / "customers.csv",
    usecols=["customer_id", "device_id", "pincode", "city"]
)

# Remove duplicate order rows before joining
orders = orders.drop_duplicates()

# Exclude QA accounts and lab store
orders = orders[
    (~orders["customer_id"].astype(str).str.startswith("QA"))
    & (orders["store_id"] != "S000")
].copy()

# Join refunds to orders and customer attributes
data = refunds.merge(
    orders,
    on="order_id",
    how="inner"
)

data = data.merge(
    customers,
    on="customer_id",
    how="left"
)

# Rider-level refund investigation
rider_summary = (
    data.groupby("rider_id")
    .agg(
        refund_count=("refund_id", "count"),
        customer_accounts=("customer_id", "nunique"),
        refund_total=("amount_inr", "sum"),
        average_refund=("amount_inr", "mean")
    )
    .sort_values("refund_total", ascending=False)
)

print("\nTOP RIDERS BY REFUND VALUE")
print(rider_summary.head(20).round(2).to_string())

# Account-level refund summary
account_summary = (
    data.groupby("customer_id")
    .agg(
        refund_count=("refund_id", "count"),
        total_refunded=("amount_inr", "sum"),
        rider_count=("rider_id", "nunique"),
        device_id=("device_id", "first"),
        pincode=("pincode", "first")
    )
    .sort_values("total_refunded", ascending=False)
)

print("\nTOP CUSTOMER ACCOUNTS BY REFUNDS")
print(account_summary.head(20).round(2).to_string())

# Save detailed investigation outputs
rider_summary.to_csv(
    OUTPUT / "rider_refund_investigation.csv"
)

account_summary.to_csv(
    OUTPUT / "customer_refund_investigation.csv"
)

data.to_csv(
    OUTPUT / "refund_order_customer_join.csv",
    index=False
)

print("\nINVESTIGATION FILES SAVED")