import pandas as pd
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
RAW = BASE / "data" / "raw"
OUTPUT = BASE / "output"

accounts_file = OUTPUT / "a7_hyderabad_core_candidates.csv"

accounts = pd.read_csv(accounts_file)
orders = pd.read_csv(
    RAW / "orders.csv",
    usecols=["order_id", "customer_id", "store_id"]
).drop_duplicates()

refunds = pd.read_csv(
    RAW / "refunds.csv",
    usecols=["refund_id", "order_id", "amount_inr"]
)

orders = orders[
    (~orders["customer_id"].astype(str).str.startswith("QA"))
    & (orders["store_id"] != "S000")
]

joined = refunds.merge(
    orders[["order_id", "customer_id"]],
    on="order_id",
    how="inner"
)

group = joined[
    joined["customer_id"].isin(accounts["customer_id"])
]

print("\nA7 TOTAL REFUNDS FOR THE 123 LINKED ACCOUNTS")
print("Accounts:", group["customer_id"].nunique())
print("Refund records:", group["refund_id"].nunique())
print("Total refunds: ₹", round(group["amount_inr"].sum(), 2))
print("Distinct riders:", orders[
    orders["customer_id"].isin(accounts["customer_id"])
]["order_id"].nunique())

print("\nRefunds by rider:")
rider_data = group.merge(
    orders[["order_id", "customer_id"]],
    on=["order_id", "customer_id"],
    how="left"
)
print("Saved analysis complete.")