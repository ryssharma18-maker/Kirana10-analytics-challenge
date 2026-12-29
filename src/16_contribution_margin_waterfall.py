from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

INPUT_FILE = ROOT / "output" / "monthly_financials.csv"
OUTPUT_DIR = ROOT / "output"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(INPUT_FILE)

# Select September and November
df["month"] = df["month"].astype(str)

selected = df[
    df["month"].isin(["2026-09", "2026-11"])
].set_index("month")

if not {"2026-09", "2026-11"}.issubset(selected.index):
    raise ValueError("September or November data missing.")

sep = selected.loc["2026-09"]
nov = selected.loc["2026-11"]

# Calculate per-order financial components
components = {
    "Net revenue": "net_revenue",
    "COGS": "cogs",
    "Rider payout": "rider_payout",
    "Packaging": "packaging_cost",
    "Payment fee": "payment_fee",
    "Refunds": "refunds",
}

rows = []

start_cm = sep["contribution_margin"] / sep["orders"]
end_cm = nov["contribution_margin"] / nov["orders"]

running_cm = start_cm

# Revenue impact: higher revenue improves CM
revenue_impact = (
    nov["net_revenue"] / nov["orders"]
    - sep["net_revenue"] / sep["orders"]
)

rows.append({
    "component": "Net revenue",
    "september_per_order": (
        sep["net_revenue"] / sep["orders"]
    ),
    "november_per_order": (
        nov["net_revenue"] / nov["orders"]
    ),
    "impact_on_cm": revenue_impact,
    "running_cm": running_cm + revenue_impact
})

running_cm += revenue_impact

# Cost impacts: higher costs reduce CM
for label, column in list(components.items())[1:]:

    sep_cost = sep[column] / sep["orders"]
    nov_cost = nov[column] / nov["orders"]

    impact = sep_cost - nov_cost

    running_cm += impact

    rows.append({
        "component": label,
        "september_per_order": sep_cost,
        "november_per_order": nov_cost,
        "impact_on_cm": impact,
        "running_cm": running_cm
    })

bridge = pd.DataFrame(rows)

# Add opening and closing CM
print("\nCONTRIBUTION MARGIN WATERFALL")
print(f"September CM/order: ₹{start_cm:.2f}")

print("\nCOMPONENT IMPACTS")
print(bridge.round(2).to_string(index=False))

print(f"\nCalculated November CM/order: ₹{running_cm:.2f}")
print(f"Actual November CM/order: ₹{end_cm:.2f}")

print("\nTOTAL CM CHANGE")
print(f"Change: ₹{end_cm - start_cm:.2f} per order")

# Reconciliation check
difference = running_cm - end_cm

print(f"Reconciliation difference: ₹{difference:.6f}")

if abs(difference) > 0.02:
    print("WARNING: Waterfall does not reconcile.")
else:
    print("Waterfall reconciles successfully.")

# Save bridge
output_file = OUTPUT_DIR / "contribution_margin_waterfall.csv"
bridge.to_csv(output_file, index=False)

print("\nSaved:", output_file)