import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "processed"
RAW_DIR = BASE_DIR / "data" / "raw"
OUTPUT_DIR = BASE_DIR / "output"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

orders = pd.read_csv(DATA_DIR / "clean_financial_orders.csv")

# Load refunds and aggregate to one row per order
refunds = pd.read_csv(RAW_DIR / "refunds.csv")

refund_summary = (
    refunds.groupby("order_id", as_index=False)
    .agg(refund_amount=("amount_inr", "sum"))
)

# Join aggregated refunds to orders
df = orders.merge(
    refund_summary,
    on="order_id",
    how="left",
    validate="one_to_one"
)

df["refund_amount"] = df["refund_amount"].fillna(0)

# Calculate financial components
df["net_revenue"] = (
    df["gmv"] - df["discount"] + df["delivery_fee"]
)

df["cogs"] = df["gmv"] * 0.76

df["rider_payout"] = (
    32 + 1.50 * df["delivered_minutes"]
)

df["packaging_cost"] = 6

df["payment_fee"] = 0.0

payment_mask = df["payment_method"].isin(["UPI", "card"])

df.loc[payment_mask, "payment_fee"] = (
    df.loc[payment_mask, "net_revenue"] * 0.018
)

df["contribution_margin"] = (
    df["net_revenue"]
    - df["cogs"]
    - df["rider_payout"]
    - df["packaging_cost"]
    - df["payment_fee"]
    - df["refund_amount"]
)

# Monthly aggregation
df["order_ts_utc"] = pd.to_datetime(
    df["order_ts_utc"], utc=True
)

df["month"] = (
    df["order_ts_utc"]
    .dt.tz_convert("Asia/Kolkata")
    .dt.strftime("%Y-%m")
)

monthly = (
    df.groupby("month")
    .agg(
        orders=("order_id", "count"),
        gmv=("gmv", "sum"),
        net_revenue=("net_revenue", "sum"),
        cogs=("cogs", "sum"),
        rider_payout=("rider_payout", "sum"),
        packaging_cost=("packaging_cost", "sum"),
        payment_fee=("payment_fee", "sum"),
        refunds=("refund_amount", "sum"),
        contribution_margin=("contribution_margin", "sum")
    )
    .reset_index()
)

monthly["cm_per_order"] = (
    monthly["contribution_margin"] / monthly["orders"]
)

df.to_csv(OUTPUT_DIR / "order_level_financials.csv", index=False)
monthly.to_csv(OUTPUT_DIR / "monthly_financials.csv", index=False)

print("\nMONTHLY FINANCIAL RESULTS")
print(monthly.round(2).to_string(index=False))

print("\nSaved order-level and monthly financial datasets.")