import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "data" / "processed" / "clean_financial_orders.csv"
OUTPUT_DIR = BASE_DIR / "output"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

columns = [
    "order_id",
    "order_ts_utc",
    "store_id",
    "gmv",
    "discount",
    "coupon_code",
    "payment_method"
]

parts = []

for chunk in pd.read_csv(
    DATA_FILE,
    usecols=columns,
    chunksize=50000
):
    chunk["order_ts_utc"] = pd.to_datetime(
        chunk["order_ts_utc"], utc=True
    )

    chunk["month"] = (
        chunk["order_ts_utc"]
        .dt.tz_convert("Asia/Kolkata")
        .dt.strftime("%Y-%m")
    )

    parts.append(chunk)

df = pd.concat(parts, ignore_index=True)

# Monthly promotion summary
monthly = (
    df.groupby("month")
    .agg(
        orders=("order_id", "count"),
        total_gmv=("gmv", "sum"),
        total_discount=("discount", "sum"),
        average_discount=("discount", "mean"),
        discounted_orders=("discount", lambda x: (x > 0).sum())
    )
    .reset_index()
)

monthly["discount_pct_of_gmv"] = (
    monthly["total_discount"] / monthly["total_gmv"] * 100
)

# Coupon-level summary
df["coupon_code"] = (
    df["coupon_code"].fillna("NO_COUPON")
)

coupon = (
    df.groupby(["month", "coupon_code"])
    .agg(
        orders=("order_id", "count"),
        gmv=("gmv", "sum"),
        discount=("discount", "sum"),
        average_discount=("discount", "mean")
    )
    .reset_index()
)

monthly.to_csv(
    OUTPUT_DIR / "monthly_discount_audit.csv",
    index=False
)

coupon.to_csv(
    OUTPUT_DIR / "coupon_discount_audit.csv",
    index=False
)

print("\nMONTHLY DISCOUNT AUDIT")
print(monthly.round(2).to_string(index=False))

print("\nOCTOBER AND NOVEMBER COUPONS")
print(
    coupon[coupon["month"].isin(["2026-10", "2026-11"])]
    .sort_values("discount", ascending=False)
    .head(20)
    .to_string(index=False)
)

print("\nAUDIT FILES SAVED")