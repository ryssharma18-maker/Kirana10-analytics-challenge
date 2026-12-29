import pandas as pd
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
df = pd.read_csv(BASE / "output" / "refund_order_customer_join.csv")

riders = ["RD1598", "RD8567", "RD9255", "RD6214"]

suspect = df[df["rider_id"].isin(riders)].copy()

# One row per customer, with number of candidate riders involved
account_riders = suspect.groupby("customer_id").agg(
    rider_count=("rider_id", "nunique"),
    refund_count=("refund_id", "nunique"),
    total_refund=("amount_inr", "sum"),
    device_id=("device_id", "first"),
    pincode=("pincode", "first"),
    city=("city", "first")
).reset_index()

# Accounts associated with all four candidate riders
all_four = account_riders[account_riders["rider_count"] == 4].copy()

# Accounts associated with all four riders AND concentrated in the two
# dominant Hyderabad pincodes
core = all_four[
    (all_four["city"] == "Hyderabad") &
    (all_four["pincode"].isin([500032, 500081]))
].copy()

print("\nALL FOUR RIDERS")
print("Accounts:", len(all_four))
print("Refund records:", int(all_four["refund_count"].sum()))
print("Refund total: ₹", round(all_four["total_refund"].sum(), 2))

print("\nHYDERABAD CORE")
print("Accounts:", len(core))
print("Refund records:", int(core["refund_count"].sum()))
print("Refund total: ₹", round(core["total_refund"].sum(), 2))

print("\nCORE ACCOUNT DEVICE BREAKDOWN")
print(core.groupby("device_id").agg(
    accounts=("customer_id", "nunique"),
    refunds=("refund_count", "sum"),
    amount=("total_refund", "sum")
).round(2).to_string())

print("\nCORE ACCOUNT PINCODE BREAKDOWN")
print(core.groupby("pincode").agg(
    accounts=("customer_id", "nunique"),
    refunds=("refund_count", "sum"),
    amount=("total_refund", "sum")
).round(2).to_string())

core.to_csv(BASE / "output" / "a7_hyderabad_core_candidates.csv", index=False)
print("\nSaved: output/a7_hyderabad_core_candidates.csv")
