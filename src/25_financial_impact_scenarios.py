import pandas as pd
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
OUTPUT = BASE / "output"

fest50_orders = 96277
months_observed = 2

reductions = [10, 20, 30, 40, 50]

rows = []

for reduction in reductions:
    total_saving = fest50_orders * reduction

    rows.append({
        "discount_reduction_per_order_inr": reduction,
        "orders_assumed": fest50_orders,
        "two_month_gross_saving_inr": round(total_saving, 2),
        "monthly_gross_saving_inr": round(
            total_saving / months_observed, 2
        ),
        "assumption": "Constant FEST50 order volume; no demand or retention impact"
    })

df = pd.DataFrame(rows)

df.to_csv(
    OUTPUT / "financial_impact_scenarios.csv",
    index=False
)

print(df.to_string(index=False))
print("\nSaved: output/financial_impact_scenarios.csv")