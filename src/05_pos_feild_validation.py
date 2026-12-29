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

# Read only the relevant stores and dates in chunks
for chunk in pd.read_csv(
    DATA_FILE,
    usecols=columns,
    chunksize=50000
):
    chunk["order_ts_ist"] = pd.to_datetime(
        chunk["order_ts_ist"], utc=True
    ).dt.tz_convert("Asia/Kolkata")

    chunk["date"] = chunk["order_ts_ist"].dt.strftime("%Y-%m-%d")

    chunk = chunk[
        chunk["store_id"].isin(["P01", "P02", "P03"])
        & chunk["date"].between("2026-09-10", "2026-10-07")
    ].copy()

    if not chunk.empty:
        parts.append(chunk)

data = pd.concat(parts, ignore_index=True)

# Calculate daily field-level statistics
def median_nonzero(series):
    values = series[series > 0]
    return values.median() if len(values) else 0

daily = (
    data.groupby(["store_id", "date"])
    .agg(
        orders=("gmv", "size"),
        median_gmv=("gmv", "median"),
        median_discount=("discount", "median"),
        nonzero_discount_median=("discount", median_nonzero),
        median_delivery_fee=("delivery_fee", "median"),
        nonzero_delivery_fee_median=("delivery_fee", median_nonzero),
        pct_gmv_above_10000=(
            "gmv", lambda x: (x > 10000).mean() * 100
        ),
        pct_discount_above_1000=(
            "discount", lambda x: (x > 1000).mean() * 100
        )
    )
    .reset_index()
)

# Candidate interpretation only: do not overwrite original values
daily["candidate_gmv_div100"] = daily["median_gmv"] / 100
daily["candidate_discount_div100"] = (
    daily["nonzero_discount_median"] / 100
)

daily["candidate_delivery_fee_div100"] = (
    daily["nonzero_delivery_fee_median"] / 100
)

# Display the transition period
daily = daily.sort_values(["store_id", "date"])

output_file = OUTPUT_DIR / "pos_field_validation.csv"
daily.to_csv(output_file, index=False)

print("\nPOS FIELD VALIDATION")
print(daily.to_string(index=False))

print("\nSaved:", output_file)