import pandas as pd
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
FILE = BASE / "output" / "refund_order_customer_join.csv"
OUT = BASE / "output"

df = pd.read_csv(FILE)

candidate_riders = ["RD1598", "RD8567", "RD9255", "RD6214"]

# Refund activity associated with the four candidate riders
suspect = df[df["rider_id"].isin(candidate_riders)].copy()

print("\n1. REFUNDS BY CANDIDATE RIDER")
print(
    suspect.groupby("rider_id").agg(
        refunds=("refund_id", "count"),
        accounts=("customer_id", "nunique"),
        refund_total=("amount_inr", "sum")
    ).round(2).to_string()
)

# Account-to-rider relationship matrix
edges = (
    suspect.groupby(["customer_id", "rider_id"])
    .agg(
        refunds=("refund_id", "count"),
        amount=("amount_inr", "sum")
    )
    .reset_index()
)

matrix = edges.pivot_table(
    index="customer_id",
    columns="rider_id",
    values="refunds",
    aggfunc="sum",
    fill_value=0
)

matrix["candidate_riders_count"] = (
    matrix[candidate_riders] > 0
).sum(axis=1)

print("\n2. CUSTOMER ACCOUNTS LINKED TO MULTIPLE CANDIDATE RIDERS")
multi = matrix[matrix["candidate_riders_count"] >= 2].copy()
print("Accounts linked to 2 or more candidate riders:", len(multi))
print(multi.sort_values(
    "candidate_riders_count", ascending=False
).head(30).to_string())

# Device and pincode concentration among accounts linked to candidate riders
account_info = (
    suspect.groupby("customer_id")
    .agg(
        refund_total=("amount_inr", "sum"),
        refund_count=("refund_id", "count"),
        device_id=("device_id", "first"),
        pincode=("pincode", "first"),
        city=("city", "first")
    )
)

print("\n3. DEVICE CLUSTERS")
print(
    account_info.groupby("device_id").agg(
        accounts=("device_id", "size"),
        refunds=("refund_count", "sum"),
        refund_total=("refund_total", "sum"),
        pincodes=("pincode", "nunique")
    ).sort_values("accounts", ascending=False).head(20).round(2).to_string()
)

print("\n4. PINCODE CLUSTERS")
print(
    account_info.groupby(["city", "pincode"]).agg(
        accounts=("refund_total", "size"),
        refunds=("refund_count", "sum"),
        refund_total=("refund_total", "sum")
    ).sort_values("accounts", ascending=False).head(20).round(2).to_string()
)

# Save relationship evidence
edges.to_csv(OUT / "a7_rider_customer_edges.csv", index=False)
matrix.to_csv(OUT / "a7_rider_customer_matrix.csv")
account_info.to_csv(OUT / "a7_candidate_account_summary.csv")

print("\nInvestigation files saved in output.")
