from pathlib import Path
import pandas as pd

# --------------------------------------------------
# 1. PATHS
# --------------------------------------------------

ROOT = Path(__file__).resolve().parents[1]

CUSTOMERS_FILE = ROOT / "data" / "raw" / "customers.csv"
MARKETING_FILE = ROOT / "data" / "raw" / "marketing_spend.csv"

OUTPUT_DIR = ROOT / "output"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

CHANNELS = [
    "google_ads",
    "meta_ads",
    "referral",
    "influencer"
]

# --------------------------------------------------
# 2. LOAD DATA
# --------------------------------------------------

customers = pd.read_csv(CUSTOMERS_FILE)
marketing = pd.read_csv(MARKETING_FILE)

print("Customers loaded:", len(customers))
print("Marketing rows loaded:", len(marketing))

# --------------------------------------------------
# 3. CUSTOMER SIGNUP ANALYSIS
# --------------------------------------------------

customers["signup_ts_utc"] = pd.to_datetime(
    customers["signup_ts_utc"],
    utc=True,
    errors="coerce"
)

customers["signup_ts_ist"] = (
    customers["signup_ts_utc"]
    .dt.tz_convert("Asia/Kolkata")
)

# Exclude QA accounts
customers = customers[
    ~customers["customer_id"].astype(str).str.startswith("QA")
].copy()

# October 2026 signups in IST
october_customers = customers[
    (customers["signup_ts_ist"] >= "2026-10-01") &
    (customers["signup_ts_ist"] < "2026-11-01") &
    (customers["acquisition_channel"].isin(CHANNELS))
].copy()

signup_counts = (
    october_customers
    .groupby("acquisition_channel")
    .agg(
        new_customers=("customer_id", "nunique")
    )
)

# --------------------------------------------------
# 4. MARKETING SPEND ANALYSIS
# --------------------------------------------------

marketing["date_ist"] = pd.to_datetime(
    marketing["date_ist"],
    errors="coerce"
)

marketing["spend_inr"] = pd.to_numeric(
    marketing["spend_inr"],
    errors="coerce"
)

october_marketing = marketing[
    (marketing["date_ist"] >= "2026-10-01") &
    (marketing["date_ist"] < "2026-11-01") &
    (marketing["channel"].isin(CHANNELS))
].copy()

spend = (
    october_marketing
    .groupby("channel")
    .agg(
        total_spend=("spend_inr", "sum")
    )
)

# --------------------------------------------------
# 5. CALCULATE CAC
# --------------------------------------------------

result = pd.DataFrame(index=CHANNELS)

result.index.name = "channel"

result = result.join(spend)
result = result.join(signup_counts)

result = result.fillna(0)

result["total_spend"] = result["total_spend"].astype(float)
result["new_customers"] = result["new_customers"].astype(int)

result["cac"] = 0.0

valid = result["new_customers"] > 0

result.loc[valid, "cac"] = (
    result.loc[valid, "total_spend"] /
    result.loc[valid, "new_customers"]
)

result = result.reset_index()

# --------------------------------------------------
# 6. DISPLAY RESULTS
# --------------------------------------------------

print("\nOCTOBER 2026 CUSTOMER ACQUISITION COST")

print(
    result.round(2).to_string(index=False)
)

print("\nTOTAL OCTOBER MARKETING SPEND:")
print(round(result["total_spend"].sum(), 2))

print("\nTOTAL NEW CUSTOMERS:")
print(result["new_customers"].sum())

# --------------------------------------------------
# 7. SAVE RESULTS
# --------------------------------------------------

output_file = OUTPUT_DIR / "october_marketing_cac.csv"

result.to_csv(
    output_file,
    index=False
)

print("\nSaved:", output_file)
print("\nMARKETING CAC ANALYSIS COMPLETED.")