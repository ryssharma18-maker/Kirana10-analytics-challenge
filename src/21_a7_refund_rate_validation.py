import pandas as pd
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
RAW = BASE / "data" / "raw"

orders = pd.read_csv(
    RAW / "orders.csv",
    usecols=["order_id", "customer_id", "rider_id", "store_id", "status"]
).drop_duplicates()

refunds = pd.read_csv(
    RAW / "refunds.csv",
    usecols=["refund_id", "order_id", "amount_inr"]
)

orders = orders[
    (~orders["customer_id"].astype(str).str.startswith("QA")) &
    (orders["store_id"] != "S000") &
    (orders["status"] == "delivered")
].copy()

orders["has_refund"] = orders["order_id"].isin(refunds["order_id"])

riders = ["RD1598", "RD8567", "RD9255", "RD6214"]

orders["group"] = orders["rider_id"].isin(riders).map({
    True: "Candidate riders",
    False: "Other riders"
})

summary = orders.groupby("group").agg(
    delivered_orders=("order_id", "nunique"),
    orders_with_refund=("has_refund", "sum")
)

summary["refund_order_rate_pct"] = (
    summary["orders_with_refund"] /
    summary["delivered_orders"] * 100
)

print("\nREFUND RATE COMPARISON")
print(summary.round(2).to_string())

print("\nINDIVIDUAL CANDIDATE RIDERS")
print(
    orders[orders["rider_id"].isin(riders)]
    .groupby("rider_id")
    .agg(
        delivered_orders=("order_id", "nunique"),
        refunded_orders=("has_refund", "sum")
    )
    .assign(
        refund_rate_pct=lambda x:
        x["refunded_orders"] / x["delivered_orders"] * 100
    )
    .round(2)
    .to_string()
)
