import pandas as pd
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
OUTPUT = BASE / "output"

cac = pd.read_csv(OUTPUT / "october_marketing_cac.csv")
cac = cac.set_index("channel")

influencer_cac = cac.loc["influencer", "cac"]
referral_cac = cac.loc["referral", "cac"]

monthly_budgets = [50000, 100000, 200000, 300000]

rows = []

for budget in monthly_budgets:
    influencer_customers = budget / influencer_cac
    referral_customers = budget / referral_cac

    rows.append({
        "monthly_budget_inr": budget,
        "channel": "Influencer",
        "customers_at_observed_cac": round(influencer_customers, 1)
    })

    rows.append({
        "monthly_budget_inr": budget,
        "channel": "Referral",
        "customers_at_observed_cac": round(referral_customers, 1)
    })

df = pd.DataFrame(rows)
df.to_csv(OUTPUT / "marketing_reallocation_scenarios.csv", index=False)

print(df.to_string(index=False))
print("\nCAC gap:", round(influencer_cac - referral_cac, 2))
print("Saved: output/marketing_reallocation_scenarios.csv")