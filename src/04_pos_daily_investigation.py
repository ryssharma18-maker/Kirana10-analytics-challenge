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

for chunk in pd.read_csv(
    DATA_FILE,
    usecols=columns,
    chunksize=50000
):
    chunk["order_ts_ist"] = pd.to_datetime(
        chunk["order_ts_ist"], utc=True
    ).dt.tz_convert("Asia/Kolkata")

    # Extract local calendar date
    chunk["date"] = chunk["order_ts_ist"].dt.strftime("%Y-%m-%d")

    # Keep Pune stores and comparison stores
    parts.append(chunk)

data = pd.concat(parts, ignore_index=True)

daily = (
    data.groupby(["store_id", "date"])
    .agg(
        orders=("gmv", "size"),
        median_gmv=("gmv", "median"),
        median_discount=("discount", "median"),
        median_delivery_fee=("delivery_fee", "median"),
        pct_gmv_above_10000=(
            "gmv", lambda x: (x > 10000).mean() * 100
        ),
        pct_discount_above_1000=(
            "discount", lambda x: (x > 1000).mean() * 100
        ),
        pct_zero_delivery_fee=(
            "delivery_fee", lambda x: (x == 0).mean() * 100
        )
    )
    .reset_index()
)

# Focus on the three suspected Pune stores
pune = daily[
    daily["store_id"].isin(["P01", "P02", "P03"])
].copy()

pune = pune.sort_values(["store_id", "date"])

output_file = OUTPUT_DIR / "pos_daily_investigation.csv"
pune.to_csv(output_file, index=False)

# Display days with unusually high median GMV
suspicious = pune[pune["median_gmv"] > 10000]

print("\nPUNE POS DAILY INVESTIGATION")
print("\nFirst suspicious days:")
print(suspicious.head(30).to_string(index=False))

print("\nLast normal days:")
print(
    pune[pune["median_gmv"] < 1000]
    .groupby("store_id")
    .tail(5)
    .to_string(index=False)
)

print("\nSaved:", output_file)