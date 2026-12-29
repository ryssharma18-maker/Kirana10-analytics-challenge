import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "data" / "processed" / "clean_delivered_orders.csv"
OUTPUT_DIR = BASE_DIR / "output"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

columns = [
    "store_id",
    "order_ts_ist",
    "gmv",
    "discount",
    "delivery_fee"
]

parts = []

# Read in chunks to control memory usage
for chunk in pd.read_csv(
    DATA_FILE,
    usecols=columns,
    chunksize=50000
):
    # Convert timestamp to a consistent IST datetime
    chunk["order_ts_ist"] = pd.to_datetime(
        chunk["order_ts_ist"],
        utc=True
    ).dt.tz_convert("Asia/Kolkata")

    chunk["month"] = (
        chunk["order_ts_ist"].dt.to_period("M").astype(str)
    )

    parts.append(chunk)

# Combine the small selected columns
data = pd.concat(parts, ignore_index=True)

# Calculate store-month statistics
audit = (
    data.groupby(["store_id", "month"])
    .agg(
        orders=("gmv", "size"),
        median_gmv=("gmv", "median"),
        median_discount=("discount", "median"),
        median_delivery_fee=("delivery_fee", "median"),
        p95_gmv=("gmv", lambda x: x.quantile(0.95))
    )
    .reset_index()
)

# Display suspiciously high median GMV values
overall_median = data["gmv"].median()

audit["gmv_multiple_of_overall"] = (
    audit["median_gmv"] / overall_median
)

audit = audit.sort_values(
    "gmv_multiple_of_overall",
    ascending=False
)

output_file = OUTPUT_DIR / "pos_migration_audit.csv"
audit.to_csv(output_file, index=False)

print("\nPOS MIGRATION AUDIT")
print("Overall median GMV:", overall_median)
print("\nHighest store-month GMV multiples:")
print(audit.head(20).to_string(index=False))

print("\nSaved:", output_file)