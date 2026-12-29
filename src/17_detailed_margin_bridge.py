from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "processed" / "clean_financial_orders.csv"
OUTPUT = ROOT / "output"
OUTPUT.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(
    DATA_FILE,
    usecols=[
        "order_id", "order_ts_utc", "gmv", "discount",
        "delivery_fee", "delivered_minutes", "payment_method"
    ]
)

# Load refunds and aggregate by order
refunds = pd.read_csv(ROOT / "data" / "raw" / "refunds.csv")
refunds = refunds.groupby("order_id")["amount_inr"].sum()

df["refunds"] = df["order_id"].map(refunds).fillna(0)

# Build financial components
df["cogs"] = df["gmv"] * 0.76
df["rider_payout"] = 32 + 1.50 * df["delivered_minutes"]
df["packaging"] = 6

df["payment_fee"] = 0.0
mask = df["payment_method"].isin(["UPI", "card"])

net_revenue = df["gmv"] - df["discount"] + df["delivery_fee"]

df.loc[mask, "payment_fee"] = net_revenue[mask] * 0.018

df["month"] = (
    pd.to_datetime(df["order_ts_utc"], utc=True)
    .dt.tz_convert("Asia/Kolkata")
    .dt.strftime("%Y-%m")
)

components = [
    "gmv", "discount", "delivery_fee", "cogs",
    "rider_payout", "packaging", "payment_fee", "refunds"
]

monthly = (
    df[df["month"].isin(["2026-09", "2026-11"])]
    .groupby("month")
    .agg(
        orders=("order_id", "nunique"),
        **{c: (c, "sum") for c in components}
    )
)

sep = monthly.loc["2026-09"]
nov = monthly.loc["2026-11"]

# Per-order changes and their effect on contribution margin
rows = []

for component in components:
    sep_value = sep[component] / sep["orders"]
    nov_value = nov[component] / nov["orders"]

    if component in ["gmv", "delivery_fee"]:
        impact = nov_value - sep_value
    else:
        impact = sep_value - nov_value

    # Discount and all costs are deductions from margin.
    if component == "discount":
        impact = sep_value - nov_value

    rows.append({
        "component": component,
        "september_per_order": sep_value,
        "november_per_order": nov_value,
        "impact_on_cm": impact
    })

bridge = pd.DataFrame(rows)

bridge.to_csv(
    OUTPUT / "detailed_margin_bridge.csv",
    index=False
)

print("\nDETAILED SEPTEMBER-NOVEMBER BRIDGE")
print(bridge.round(2).to_string(index=False))

print("\nSaved:", OUTPUT / "detailed_margin_bridge.csv")