import pandas as pd
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
OUTPUT = BASE / "output"

actions = [
    {
        "priority": 1,
        "initiative": "FEST50 discount control",
        "timeline": "Days 1-30",
        "owner": "Chief Growth Officer",
        "baseline": "FEST50 discount averaged about ₹150 per order",
        "action": "Introduce contribution-margin floors and controlled eligibility",
        "kpi": "Discount per order; CM per order; incremental repeat rate",
        "measurement": "A/B test eligible customers against a holdout group",
        "impact_status": "To be quantified through experiment"
    },
    {
        "priority": 2,
        "initiative": "B03 delivery recovery",
        "timeline": "Days 1-30",
        "owner": "Head of City Operations",
        "baseline": "68.60% late deliveries in November",
        "action": "Audit staffing, picker capacity, dispatch and delivery radius",
        "kpi": "Late delivery rate; orders per picker; delivery minutes",
        "measurement": "Compare weekly B03 performance with baseline and matched stores",
        "impact_status": "To be quantified from order-level CM and service recovery"
    },
    {
        "priority": 3,
        "initiative": "Hyderabad refund investigation",
        "timeline": "Days 1-30",
        "owner": "Risk and Trust Lead",
        "baseline": "123 linked accounts; ₹20.30 lakh refunds",
        "action": "Review evidence, refund reasons, device links and rider assignments",
        "kpi": "Refund rate; confirmed abuse rate; false-positive rate",
        "measurement": "Case-level investigation and controlled policy review",
        "impact_status": "Do not book savings until cases are verified"
    },
    {
        "priority": 4,
        "initiative": "Marketing CAC reallocation",
        "timeline": "Days 31-60",
        "owner": "Chief Marketing Officer",
        "baseline": "Influencer CAC ₹3,711; referral CAC ₹116",
        "action": "Pause scaling of weak influencer campaigns; test channel incrementality",
        "kpi": "Incremental CAC; 30/60-day contribution per acquired customer",
        "measurement": "Geo or audience holdout tests",
        "impact_status": "To be quantified after incrementality testing"
    },
    {
        "priority": 5,
        "initiative": "App v5.0 conversion investigation",
        "timeline": "Days 31-90",
        "owner": "Chief Product Officer",
        "baseline": "Aggregate conversion v5.0 7.73%; v4.9 10.23%",
        "action": "Analyse city, device, cohort and funnel-level differences",
        "kpi": "City-adjusted conversion; checkout completion; contribution per session",
        "measurement": "Controlled rollout and cohort comparison",
        "impact_status": "Do not roll back based on aggregate comparison alone"
    }
]

df = pd.DataFrame(actions)

path = OUTPUT / "90_day_action_plan.csv"
df.to_csv(path, index=False)

print("90-day action plan created:")
print(path)
print()
print(df.to_string(index=False))