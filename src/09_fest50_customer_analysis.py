import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "data" / "processed" / "clean_financial_orders.csv"
OUTPUT_DIR = BASE_DIR / "output"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

columns = [
    "order_id",
    "customer_id",
    "order_ts_utc",
    "gmv",
    "coupon_code"
]

parts = []

for chunk in pd.read_csv(
    DATA_FILE,
    usecols=columns,
    chunksize=50000
):
    chunk["order_ts_utc"] = pd.to_datetime(
        chunk["order_ts_utc"], utc=True
    )

    chunk["date_ist"] = (
        chunk["order_ts_utc"]
        .dt.tz_convert("Asia/Kolkata")
    )

    chunk["month"] = chunk["date_ist"].dt.strftime("%Y-%m")

    parts.append(chunk)

df = pd.concat(parts, ignore_index=True)

# Customers with at least one clean delivered order before October
existing_ids = set(
    df.loc[
        df["date_ist"] < pd.Timestamp("2026-10-01", tz="Asia/Kolkata"),
        "customer_id"
    ].unique()
)

# Identify FEST50 orders in October and November
fest50 = df[
    (df["coupon_code"] == "FEST50")
    & (df["month"].isin(["2026-10", "2026-11"]))
].copy()

fest50["existing_customer"] = (
    fest50["customer_id"].isin(existing_ids)
)

existing_fest50_orders = int(
    fest50["existing_customer"].sum()
)

total_fest50_orders = len(fest50)

existing_fest50_pct = (
    existing_fest50_orders / total_fest50_orders * 100
)

# Existing customers' average GMV per order
existing_orders = df[
    df["customer_id"].isin(existing_ids)
].copy()

period_summary = (
    existing_orders[
        existing_orders["month"].isin(
            ["2026-08", "2026-09", "2026-10", "2026-11"]
        )
    ]
    .groupby(
        existing_orders["month"]
    )
    .agg(
        orders=("order_id", "count"),
        total_gmv=("gmv", "sum")
    )
)

period_summary["avg_gmv_per_order"] = (
    period_summary["total_gmv"] / period_summary["orders"]
)

print("\nFEST50 CUSTOMER ANALYSIS")
print("Total FEST50 orders:", total_fest50_orders)
print("FEST50 orders from existing customers:", existing_fest50_orders)
print("Existing customer share (%):", round(existing_fest50_pct, 2))

print("\nEXISTING CUSTOMER GMV")
print(period_summary.round(2).to_string())

# Save results
fest50.to_csv(
    OUTPUT_DIR / "fest50_customer_orders.csv",
    index=False
)

period_summary.to_csv(
    OUTPUT_DIR / "existing_customer_gmv.csv"
)

print("\nAnalysis files saved.")