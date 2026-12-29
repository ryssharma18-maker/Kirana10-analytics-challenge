import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
ORDERS_FILE = BASE_DIR / "data" / "processed" / "clean_financial_orders.csv"
CUSTOMERS_FILE = BASE_DIR / "data" / "raw" / "customers.csv"
OUTPUT_DIR = BASE_DIR / "output"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Load only required order fields
columns = [
    "order_id",
    "customer_id",
    "order_ts_utc",
    "promised_minutes",
    "delivered_minutes"
]

parts = []

for chunk in pd.read_csv(
    ORDERS_FILE,
    usecols=columns,
    chunksize=50000
):
    chunk["order_ts_utc"] = pd.to_datetime(
        chunk["order_ts_utc"], utc=True
    )

    chunk["order_ts_ist"] = (
        chunk["order_ts_utc"]
        .dt.tz_convert("Asia/Kolkata")
    )

    parts.append(chunk)

orders = pd.concat(parts, ignore_index=True)

# Sort each customer's delivered orders chronologically
orders = orders.sort_values(
    ["customer_id", "order_ts_ist"]
).reset_index(drop=True)

orders["order_number"] = (
    orders.groupby("customer_id").cumcount() + 1
)

orders["next_order_ts"] = (
    orders.groupby("customer_id")["order_ts_ist"].shift(-1)
)

# First delivered order for every customer
first_orders = orders[orders["order_number"] == 1].copy()

# A4: Signup cohort whose first delivered order was in July
customers = pd.read_csv(CUSTOMERS_FILE)

customers["signup_ts_utc"] = pd.to_datetime(
    customers["signup_ts_utc"], utc=True
)

customers["signup_ts_ist"] = (
    customers["signup_ts_utc"]
    .dt.tz_convert("Asia/Kolkata")
)

first_orders = first_orders.merge(
    customers[["customer_id", "signup_ts_ist"]],
    on="customer_id",
    how="left",
    validate="one_to_one"
)

cohort = first_orders[
    (first_orders["signup_ts_ist"] >=
     pd.Timestamp("2026-04-01", tz="Asia/Kolkata"))
    &
    (first_orders["order_ts_ist"] >=
     pd.Timestamp("2026-07-01", tz="Asia/Kolkata"))
    &
    (first_orders["order_ts_ist"] <
     pd.Timestamp("2026-08-01", tz="Asia/Kolkata"))
].copy()

cohort["next_order_within_30_days"] = (
    cohort["next_order_ts"].notna()
    &
    ((cohort["next_order_ts"] - cohort["order_ts_ist"])
     <= pd.Timedelta(hours=720))
)

cohort_size = len(cohort)
repeat_within_30 = int(
    cohort["next_order_within_30_days"].sum()
)

retention_pct = (
    repeat_within_30 / cohort_size * 100
    if cohort_size else 0
)

# A5: First delivered orders from April through August
a5 = first_orders[
    (first_orders["order_ts_ist"] >=
     pd.Timestamp("2026-04-01", tz="Asia/Kolkata"))
    &
    (first_orders["order_ts_ist"] <
     pd.Timestamp("2026-09-01", tz="Asia/Kolkata"))
].copy()

a5["late_first_order"] = (
    a5["delivered_minutes"] >
    a5["promised_minutes"] + 5
)

# A5: Repeat must occur within 720 hours (30 days)
a5["repeat_customer"] = (
    a5["next_order_ts"].notna()
    &
    (
        (a5["next_order_ts"] - a5["order_ts_ist"])
        <= pd.Timedelta(hours=720)
    )
)

repeat_summary = (
    a5.groupby("late_first_order")
    .agg(
        customers=("customer_id", "count"),
        repeat_customers=("repeat_customer", "sum")
    )
    .reset_index()
)

repeat_summary["repeat_rate_pct"] = (
    repeat_summary["repeat_customers"]
    / repeat_summary["customers"] * 100
)

# Save outputs
cohort.to_csv(
    OUTPUT_DIR / "july_customer_cohort.csv",
    index=False
)

repeat_summary.to_csv(
    OUTPUT_DIR / "late_first_order_repeat_rate.csv",
    index=False
)

print("\nA4: JULY CUSTOMER COHORT")
print("Cohort size:", cohort_size)
print("Repeated within 30 days:", repeat_within_30)
print("30-day repeat rate (%):", round(retention_pct, 2))

print("\nA5: FIRST-ORDER DELIVERY EXPERIENCE")
print(repeat_summary.round(2).to_string(index=False))

print("\nFILES SAVED TO:", OUTPUT_DIR)
