import pandas as pd
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
OUTPUT = BASE / "output"

df = pd.read_csv(
    OUTPUT / "order_level_financials.csv",
    usecols=[
        "store_id",
        "month",
        "order_id",
        "delivered_minutes",
        "promised_minutes",
        "contribution_margin"
    ]
)

b03 = df[
    (df["store_id"] == "B03")
    & (df["month"].astype(str) == "2026-11")
].copy()

b03["late"] = (
    b03["delivered_minutes"] >
    b03["promised_minutes"] + 5
)

total = len(b03)
late = int(b03["late"].sum())

print("\nB03 NOVEMBER BASELINE")
print("Delivered orders:", total)
print("Late orders:", late)
print("Late rate:", round(late / total * 100, 2), "%")

print("\nLATE ORDER CONTRIBUTION MARGIN")
print(
    b03.groupby("late")["contribution_margin"]
    .agg(["count", "mean", "sum"])
)

print("\nSCENARIO: REDUCE LATE RATE")
for target in [50, 40, 30, 20]:
    target_late = round(total * target / 100)
    avoided_late = max(0, late - target_late)

    print(
        f"Target {target}% | "
        f"Potentially fewer late orders: {avoided_late}"
    )