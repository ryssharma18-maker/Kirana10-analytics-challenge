from pathlib import Path
import pandas as pd

# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

ROOT = Path(__file__).resolve().parents[1]

INPUT_FILE = ROOT / "data" / "raw" / "app_sessions_daily.csv"
OUTPUT_DIR = ROOT / "output"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# --------------------------------------------------
# 2. LOAD DATA
# --------------------------------------------------

print("Loading app analytics data...")

df = pd.read_csv(INPUT_FILE)

required_columns = {
    "date_ist",
    "city",
    "app_version",
    "sessions",
    "orders_placed"
}

missing_columns = required_columns - set(df.columns)

if missing_columns:
    raise ValueError(
        f"Missing required columns: {missing_columns}"
    )

print("Original rows:", len(df))

# --------------------------------------------------
# 3. CLEAN DATA TYPES
# --------------------------------------------------

df["date_ist"] = pd.to_datetime(
    df["date_ist"],
    errors="coerce"
)

# Important: CSV may load app_version as a number.
# Convert it to text before filtering.
df["app_version"] = (
    df["app_version"]
    .astype(str)
    .str.strip()
)

df["city"] = df["city"].astype(str).str.strip()

df["sessions"] = pd.to_numeric(
    df["sessions"],
    errors="coerce"
)

df["orders_placed"] = pd.to_numeric(
    df["orders_placed"],
    errors="coerce"
)

# Remove rows with invalid analytical values
df = df.dropna(
    subset=[
        "date_ist",
        "city",
        "sessions",
        "orders_placed"
    ]
).copy()

# --------------------------------------------------
# 4. FILTER SEPTEMBER-NOVEMBER 2026
# --------------------------------------------------

df = df[
    (df["date_ist"] >= "2026-09-01") &
    (df["date_ist"] < "2026-12-01") &
    (df["app_version"].isin(["4.9", "5.0"]))
].copy()

print("\nFILTER VALIDATION")
print("Filtered rows:", len(df))
print(
    "App versions:",
    df["app_version"].value_counts().to_dict()
)

if df.empty:
    raise ValueError(
        "No data found after filtering. Check app versions and dates."
    )

if (df["sessions"] <= 0).any():
    raise ValueError("Found zero or negative session counts.")

if (df["orders_placed"] < 0).any():
    raise ValueError("Found negative orders_placed values.")

# --------------------------------------------------
# 5. OVERALL CONVERSION BY APP VERSION
# --------------------------------------------------

overall = (
    df.groupby("app_version", as_index=False)
    .agg(
        sessions=("sessions", "sum"),
        orders_placed=("orders_placed", "sum")
    )
)

overall["conversion_pct"] = (
    overall["orders_placed"] /
    overall["sessions"] * 100
)

print("\nOVERALL APP CONVERSION: SEP-NOV 2026")

print(
    overall.round(2).to_string(index=False)
)

# --------------------------------------------------
# 6. CITY-LEVEL CONVERSION
# --------------------------------------------------

city_version = (
    df.groupby(
        ["city", "app_version"],
        as_index=False
    )
    .agg(
        sessions=("sessions", "sum"),
        orders_placed=("orders_placed", "sum")
    )
)

city_version["conversion_pct"] = (
    city_version["orders_placed"] /
    city_version["sessions"] * 100
)

# --------------------------------------------------
# 7. COMPARE VERSION 4.9 AND 5.0 WITHIN EACH CITY
# --------------------------------------------------

conversion = city_version.pivot(
    index="city",
    columns="app_version",
    values=[
        "sessions",
        "conversion_pct"
    ]
)

conversion.columns = [
    f"{metric}_{version}"
    for metric, version in conversion.columns
]

conversion = conversion.reset_index()

# Retain cities with both app versions
required_comparison_columns = [
    "conversion_pct_4.9",
    "conversion_pct_5.0",
    "sessions_5.0"
]

conversion = conversion.dropna(
    subset=required_comparison_columns
).copy()

if conversion.empty:
    raise ValueError(
        "No city has both app versions. "
        "Cannot calculate within-city comparison."
    )

conversion["difference_pp"] = (
    conversion["conversion_pct_5.0"] -
    conversion["conversion_pct_4.9"]
)

print("\nCITY-LEVEL APP CONVERSION COMPARISON")

print(
    conversion[
        [
            "city",
            "sessions_4.9",
            "conversion_pct_4.9",
            "sessions_5.0",
            "conversion_pct_5.0",
            "difference_pp"
        ]
    ].round(2).to_string(index=False)
)

# --------------------------------------------------
# 8. WEIGHTED WITHIN-CITY DIFFERENCE
# --------------------------------------------------

# Weight each city's difference by its version 5.0 sessions.

total_v5_sessions = conversion["sessions_5.0"].sum()

weighted_difference = (
    (
        conversion["difference_pp"] *
        conversion["sessions_5.0"]
    ).sum() /
    total_v5_sessions
)

print("\nWEIGHTED WITHIN-CITY CONVERSION DIFFERENCE")

print(
    f"Weighted difference: {weighted_difference:.2f} percentage points"
)

if weighted_difference > 0:
    print("Version 5.0 performs better in the weighted comparison.")

elif weighted_difference < 0:
    print("Version 5.0 performs worse in the weighted comparison.")

else:
    print("There is no weighted conversion difference.")

# --------------------------------------------------
# 9. SAVE RESULTS
# --------------------------------------------------

overall.to_csv(
    OUTPUT_DIR / "app_conversion_overall.csv",
    index=False
)

conversion.to_csv(
    OUTPUT_DIR / "app_conversion_city_comparison.csv",
    index=False
)

print("\nOUTPUT FILES SAVED")
print(OUTPUT_DIR / "app_conversion_overall.csv")
print(OUTPUT_DIR / "app_conversion_city_comparison.csv")

print("\nAPP CONVERSION ANALYSIS COMPLETED SUCCESSFULLY.")