from pathlib import Path
import pandas as pd

# --------------------------------------------------
# 1. PATHS
# --------------------------------------------------

ROOT = Path(__file__).resolve().parents[1]

FINANCIAL_FILE = (
    ROOT / "data" / "processed" / "clean_financial_orders.csv"
)

OUTPUT_DIR = ROOT / "output"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# --------------------------------------------------
# 2. LOAD CLEAN FINANCIAL DATA
# --------------------------------------------------

print("Loading cleaned financial dataset...")

df = pd.read_csv(FINANCIAL_FILE)

print("Rows loaded:", len(df))
print("Columns:", df.columns.tolist())

# --------------------------------------------------
# 3. VALIDATE REQUIRED COLUMNS
# --------------------------------------------------

required = {
    "order_id",
    "gmv",
    "order_ts_ist"
}

missing = required - set(df.columns)

if missing:
    raise ValueError(f"Missing columns: {missing}")

# --------------------------------------------------
# 4. CLEAN DATA TYPES
# --------------------------------------------------

df["order_ts_ist"] = pd.to_datetime(
    df["order_ts_ist"],
    errors="coerce"
)

df["gmv"] = pd.to_numeric(
    df["gmv"],
    errors="coerce"
)

df = df.dropna(
    subset=["order_id", "order_ts_ist", "gmv"]
).copy()

# Keep April-November 2026
df = df[
    (df["order_ts_ist"] >= "2026-04-01") &
    (df["order_ts_ist"] < "2026-12-01")
].copy()

# --------------------------------------------------
# 5. MONTHLY GMV AND ORDER COUNT
# --------------------------------------------------

df["month"] = (
    df["order_ts_ist"]
    .dt.strftime("%Y-%m")
)

monthly = (
    df.groupby("month")
    .agg(
        orders=("order_id", "nunique"),
        gmv=("gmv", "sum")
    )
    .reset_index()
)

monthly["average_gmv_per_order"] = (
    monthly["gmv"] / monthly["orders"]
)

# --------------------------------------------------
# 6. MONTH-ON-MONTH GROWTH
# --------------------------------------------------

monthly["gmv_mom_growth_pct"] = (
    monthly["gmv"].pct_change() * 100
)

monthly["orders_mom_growth_pct"] = (
    monthly["orders"].pct_change() * 100
)

# --------------------------------------------------
# 7. DISPLAY RESULTS
# --------------------------------------------------

print("\nCLEAN MONTHLY GMV AND ORDERS")
print(
    monthly.round(2).to_string(index=False)
)

# --------------------------------------------------
# 8. APRIL TO NOVEMBER GROWTH
# --------------------------------------------------

april = monthly.loc[
    monthly["month"] == "2026-04"
]

november = monthly.loc[
    monthly["month"] == "2026-11"
]

if len(april) == 1 and len(november) == 1:

    april_gmv = april["gmv"].iloc[0]
    november_gmv = november["gmv"].iloc[0]

    growth_pct = (
        (november_gmv / april_gmv) - 1
    ) * 100

    print("\nAPRIL-NOVEMBER GMV GROWTH")
    print(f"April GMV: ₹{april_gmv:,.2f}")
    print(f"November GMV: ₹{november_gmv:,.2f}")
    print(f"Growth: {growth_pct:.2f}%")

# --------------------------------------------------
# 9. SAVE RESULTS
# --------------------------------------------------

output_file = (
    OUTPUT_DIR / "monthly_dashboard_rebuilt.csv"
)

monthly.to_csv(
    output_file,
    index=False
)

print("\nSaved:", output_file)
print("\nMONTHLY DASHBOARD REBUILD COMPLETED.")