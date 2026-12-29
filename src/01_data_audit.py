from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"

datasets = {
    "orders": "orders.csv",
    "customers": "customers.csv",
    "stores": "stores.csv",
    "refunds": "refunds.csv",
    "marketing": "marketing_spend.csv",
    "sessions": "app_sessions_daily.csv"
}

print("\nKIRANA10 — DATA QUALITY AUDIT")
print("=" * 55)

for name, filename in datasets.items():

    path = RAW / filename

    if not path.exists():
        print(f"\nERROR: {filename} not found!")
        continue

    df = pd.read_csv(path, low_memory=False)

    print(f"\nDATASET: {name.upper()}")
    print("-" * 40)

    print("Rows:", df.shape[0])
    print("Columns:", df.shape[1])

    print("\nColumn names:")
    print(list(df.columns))

    print("\nMissing values:")
    print(df.isnull().sum())

    print("\nExact duplicate rows:", df.duplicated().sum())

print("\n" + "=" * 55)
print("DATA AUDIT COMPLETED")