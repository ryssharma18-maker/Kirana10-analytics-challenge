import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
INPUT_FILE = BASE_DIR / "data" / "processed" / "clean_delivered_orders.csv"
OUTPUT_DIR = BASE_DIR / "data" / "processed"
OUTPUT_FILE = OUTPUT_DIR / "clean_financial_orders.csv"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

PUNE_STORES = {"P01", "P02", "P03"}
MIGRATION_DATE = pd.Timestamp("2026-09-15", tz="Asia/Kolkata")

MONETARY_COLUMNS = ["gmv", "discount", "delivery_fee"]

if OUTPUT_FILE.exists():
    OUTPUT_FILE.unlink()

total_rows = 0
corrected_rows = 0
first_chunk = True

for chunk in pd.read_csv(INPUT_FILE, chunksize=50000):

    # Parse timestamps consistently
    chunk["order_ts_utc"] = pd.to_datetime(
        chunk["order_ts_utc"], utc=True
    )

    # Use IST for the migration-date decision
    order_time_ist = chunk["order_ts_utc"].dt.tz_convert(
        "Asia/Kolkata"
    )

    migration_mask = (
        chunk["store_id"].isin(PUNE_STORES)
        & (order_time_ist >= MIGRATION_DATE)
    )

    # Correct only the three affected monetary fields
    chunk.loc[migration_mask, MONETARY_COLUMNS] = (
        chunk.loc[migration_mask, MONETARY_COLUMNS] / 100
    )

    corrected_rows += int(migration_mask.sum())
    total_rows += len(chunk)

    # Save without modifying the original dataset
    chunk.to_csv(
        OUTPUT_FILE,
        mode="w" if first_chunk else "a",
        header=first_chunk,
        index=False
    )

    first_chunk = False

print("\nFINANCIAL DATASET CREATED")
print("Total orders:", total_rows)
print("Orders corrected:", corrected_rows)
print("Output:", OUTPUT_FILE)