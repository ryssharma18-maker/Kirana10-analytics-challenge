import pandas as pd
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
RAW = BASE / "data" / "raw"
OUTPUT = BASE / "output"

accounts = pd.read_csv(
    OUTPUT / "a7_hyderabad_core_candidates.csv"
)

orders = pd.read_csv(
    RAW / "orders.csv",
    usecols=["order_id", "customer_id", "rider_id", "store_id"]
).drop_duplicates()

refunds = pd.read_csv(
    RAW / "refunds.csv",
    usecols=["refund_id", "order_id", "amount_inr"]
)

orders = orders[
    (~orders["customer_id"].astype(str).str.startswith("QA"))
    & (orders["store_id"] != "S000")
]

group_orders = orders[
    orders["customer_id"].isin(accounts["customer_id"])
]

group_refunds = refunds.merge(
    group_orders[["order_id", "customer_id", "rider_id"]],
    on="order_id",
    how="inner"
)

print("\nFINAL A7 RIDER VALIDATION")
print("Unique linked accounts:", group_refunds["customer_id"].nunique())
print("Unique riders:", group_refunds["rider_id"].nunique())
print("Unique orders:", group_refunds["order_id"].nunique())
print("Refund records:", group_refunds["refund_id"].nunique())
print("Total refunds: ₹", round(group_refunds["amount_inr"].sum(), 2))

print("\nRefund totals by rider:")
print(
    group_refunds.groupby("rider_id")
    .agg(
        accounts=("customer_id", "nunique"),
        refund_records=("refund_id", "nunique"),
        refund_amount=("amount_inr", "sum")
    )
    .sort_values("refund_amount", ascending=False)
    .to_string()
)