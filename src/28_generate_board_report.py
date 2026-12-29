import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib import colors

FONT_DIR = Path(r"C:\Windows\Fonts")
pdfmetrics.registerFont(TTFont("ArialUnicode", str(FONT_DIR / "arial.ttf")))
pdfmetrics.registerFont(TTFont("ArialUnicode-Bold", str(FONT_DIR / "arialbd.ttf")))

from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, Image, KeepTogether
)

BASE = Path(__file__).resolve().parent.parent
OUTPUT = BASE / "output"
REPORTS = BASE / "reports"
REPORTS.mkdir(exist_ok=True)

PDF_PATH = REPORTS / "Kirana10_Board_Performance_Report.pdf"

def read_csv(name):
    path = OUTPUT / name
    if not path.exists():
        raise FileNotFoundError(f"Missing evidence file: {path}")
    return pd.read_csv(path)

dashboard = read_csv("monthly_dashboard_rebuilt.csv")
financials = read_csv("monthly_financials.csv")
bridge = read_csv("detailed_margin_bridge.csv")
cac = read_csv("october_marketing_cac.csv")
app = read_csv("app_conversion_overall.csv")
app_city = read_csv("app_conversion_city_comparison.csv")
stores = read_csv("november_store_late_rates.csv")
weekly = read_csv("worst_store_weekly_late_rates.csv")
discounts = read_csv("coupon_discount_audit.csv")
scenarios = read_csv("financial_impact_scenarios.csv")
marketing_scenarios = read_csv("marketing_reallocation_scenarios.csv")
action_plan = read_csv("90_day_action_plan.csv")

# -------------------------
# Charts
# -------------------------

plt.figure(figsize=(8, 3.5))
plt.plot(dashboard["month"], dashboard["gmv"] / 1_000_000, marker="o")
plt.title("Rebuilt Monthly GMV")
plt.ylabel("GMV (₹ million)")
plt.xticks(rotation=35)
plt.tight_layout()
gmv_chart = REPORTS / "chart_monthly_gmv.png"
plt.savefig(gmv_chart, dpi=180)
plt.close()

# True cumulative contribution-margin waterfall
components = bridge["component"].tolist()
impacts = bridge["impact_on_cm"].astype(float).tolist()

start_cm = 18.13
running = start_cm

labels = ["September CM"] + components + ["November CM"]
bottoms = [0.0]
heights = [start_cm]
colors_list = ["#24527A"]

for impact in impacts:
    next_value = running + impact
    bottoms.append(min(running, next_value))
    heights.append(abs(impact))
    colors_list.append("#C0504D" if impact < 0 else "#70AD47")
    running = next_value

bottoms.append(0.0)
heights.append(running)
colors_list.append("#24527A")

fig, ax = plt.subplots(figsize=(8, 3.8))
x = list(range(len(labels)))
ax.bar(x, heights, bottom=bottoms, color=colors_list, width=0.65)
ax.axhline(0, color="black", linewidth=0.8)
ax.set_xticks(x)
ax.set_xticklabels(labels, rotation=38, ha="right", fontsize=8)
ax.set_ylabel("Contribution margin (INR per order)")
ax.set_title("September to November CM Waterfall")
ax.set_ylim(min(-80, min(bottoms) - 8), max(25, max(running, start_cm) + 8))
ax.grid(axis="y", alpha=0.2)
fig.tight_layout()
bridge_chart = REPORTS / "chart_margin_bridge.png"
plt.savefig(bridge_chart, dpi=180, bbox_inches="tight")
plt.close()


plt.figure(figsize=(7, 3.5))
plt.bar(cac["channel"], cac["cac"])
plt.title("October Customer Acquisition Cost")
plt.ylabel("CAC (₹)")
plt.xticks(rotation=20)
plt.tight_layout()
cac_chart = REPORTS / "chart_marketing_cac.png"
plt.savefig(cac_chart, dpi=180)
plt.close()

# -------------------------
# Document styles
# -------------------------

styles = getSampleStyleSheet()

# Use a Unicode font throughout the PDF.
for style_name in styles.byName:
    styles[style_name].fontName = "ArialUnicode"


styles.add(ParagraphStyle(
    name="CoverTitle",
    fontName="ArialUnicode",
    parent=styles["Title"],
    fontSize=23,
    leading=28,
    alignment=TA_CENTER,
    textColor=colors.HexColor("#17365D"),
    spaceAfter=12
))

styles.add(ParagraphStyle(
    name="Section",
    fontName="ArialUnicode",
    parent=styles["Heading1"],
    fontSize=16,
    leading=20,
    textColor=colors.HexColor("#17365D"),
    spaceBefore=8,
    spaceAfter=9
))

styles.add(ParagraphStyle(
    name="SubSection",
    fontName="ArialUnicode",
    parent=styles["Heading2"],
    fontSize=11,
    leading=14,
    textColor=colors.HexColor("#24527A"),
    spaceBefore=7,
    spaceAfter=5
))

styles.add(ParagraphStyle(
    name="SmallText",
    fontName="ArialUnicode",
    parent=styles["BodyText"],
    fontSize=8,
    leading=11,
    spaceAfter=5
))

styles.add(ParagraphStyle(
    name="BodyCustom",
    fontName="ArialUnicode",
    parent=styles["BodyText"],
    fontSize=9,
    leading=13,
    spaceAfter=7
))

story = []

def P(text, style="BodyCustom"):
    story.append(Paragraph(str(text), styles[style]))

def heading(text):
    P(text, "Section")

def subheading(text):
    P(text, "SubSection")

def bullet(text):
    P("• " + text)

def add_table(data, widths=None, font_size=7):
    table = Table(data, colWidths=widths, repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#17365D")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "ArialUnicode-Bold"),
        ("FONTNAME", (0, 1), (-1, -1), "ArialUnicode"),
        ("FONTSIZE", (0, 0), (-1, -1), font_size),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#B7C9D6")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [colors.white, colors.HexColor("#EEF3F7")]),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(table)
    story.append(Spacer(1, 5))

def page():
    story.append(PageBreak())

def money(value):
    return f"₹{value:,.2f}"

# ==========================================================
# PAGE 1 — ANSWER SHEET
# ==========================================================

P("KIRANA10", "CoverTitle")
P("Hack4Hack Analytics Challenge 2026 — Round 1", "Heading2")
P("Part A: Numerical Answer Sheet", "Section")

answers = [
    ["Question", "Answer"],
    ["A1 — Clean delivered orders", "473,660"],
    ["A2 — October net revenue", "₹2,44,41,776.73"],
    ["A3 — CM per order",
     "September: ₹18.13 | November: -₹69.92"],
    ["A4 — July cohort",
     "7,297 customers | 71.50% repeated within 30 days"],
    ["A5 — First-order lateness and repeat",
     "Late: 59.18% | On-time: 72.87%"],
    ["A6 — Worst November store",
     "B03: 68.60% late; first week above 25%: 7 Sep 2026"],
    ["A7 — Refund-risk group",
     "RD1598, RD8567, RD9255, RD6214; 123 accounts; ₹20,30,495.99"],
    ["A8 — App conversion",
     "v4.9: 10.23% | v5.0: 7.73% aggregate; +0.74 pp weighted within-city"],
    ["A9 — FEST50 existing customers",
     "67.31%; existing-customer GMV/order: ₹429.57 to ₹386.56"],
    ["A10 — October CAC",
     "Google ₹224.82 | Meta ₹181.06 | Referral ₹115.74 | Influencer ₹3,711.42"],
]
add_table(answers, [48*mm, 125*mm], 7)

P(
    "<b>Scope:</b> Clean delivered orders, April–November 2026, unless a question "
    "specifies another period. Currency values are INR.",
    "SmallText"
)
P(
    "<b>Important:</b> Refund-risk findings identify an anomalous linked group; "
    "they do not establish fraud or collusion.",
    "SmallText"
)

# ==========================================================
# PAGE 2 — EXECUTIVE SUMMARY
# ==========================================================

page()
heading("1. Executive Summary")

P(
    "Kirana10 has achieved substantial order and GMV growth, but the quality "
    "of that growth deteriorated sharply in October and November. Rebuilt GMV "
    "increased from ₹1.94 crore in April to ₹3.53 crore in November, an "
    "increase of approximately 81.63%. Delivered orders increased from "
    "45,572 to 89,033."
)

P(
    "Despite this growth, contribution margin per delivered order fell from "
    "₹18.13 in September to -₹69.92 in November. The largest adverse component "
    "was the increase in discount per order, followed by lower GMV per order."
)

subheading("Board-level verdicts")
bullet("<b>Growth:</b> Real in the cleaned dataset, but absolute GMV differs from the CEO's rounded headline figures.")
bullet("<b>Profitability:</b> Discount economics are the largest quantified driver of the September-to-November CM deterioration.")
bullet("<b>Operations:</b> B03 shows an extreme and sustained late-delivery anomaly beginning in September.")
bullet("<b>Refund risk:</b> A concentrated Hyderabad account/rider network warrants investigation.")
bullet("<b>Product:</b> Aggregate v5.0 conversion is lower, but within-city comparisons point in the opposite direction.")
bullet("<b>Marketing:</b> Influencer attributed CAC is exceptionally high relative to referral CAC.")

P(
    "<b>Recommended priorities:</b> control promotional economics, recover B03 "
    "service levels, investigate the Hyderabad refund cluster, test marketing "
    "incrementality, and diagnose app conversion by city and funnel stage."
)

# ==========================================================
# PAGE 3 — DASHBOARD
# ==========================================================

page()
heading("2. Reconstructed Performance Dashboard")

story.append(Image(str(gmv_chart), width=170*mm, height=74*mm))

dashboard_table = [["Month", "Delivered orders", "GMV (₹)", "GMV/order (₹)"]]
for _, r in dashboard.iterrows():
    dashboard_table.append([
        str(r["month"]),
        f'{int(r["orders"]):,}',
        f'{r["gmv"]:,.0f}',
        f'{r["average_gmv_per_order"]:,.2f}'
    ])
add_table(dashboard_table, [30*mm, 42*mm, 55*mm, 42*mm], 7)

P(
    "April-to-November rebuilt GMV growth is approximately 81.63%. "
    "The CEO's stated figures of approximately ₹2.04 crore and ₹3.70 crore "
    "are higher than the rebuilt values of approximately ₹1.94 crore and "
    "₹3.53 crore. The headline growth rate is similar, but the absolute "
    "monthly values should be reconciled with the source dashboard."
)

# ==========================================================
# PAGE 4 — CONTRIBUTION MARGIN
# ==========================================================

page()
heading("3. Contribution Margin Deterioration")

P(
    "Contribution margin per delivered order deteriorated from +₹18.13 in "
    "September to -₹69.92 in November, a decline of approximately ₹88.05."
)

story.append(Image(str(bridge_chart), width=170*mm, height=75*mm))

bridge_table = [["Component", "September/order", "November/order", "CM impact"]]
for _, r in bridge.iterrows():
    bridge_table.append([
        str(r["component"]),
        f'{r["september_per_order"]:,.2f}',
        f'{r["november_per_order"]:,.2f}',
        f'{r["impact_on_cm"]:+,.2f}'
    ])
add_table(bridge_table, [38*mm, 43*mm, 43*mm, 43*mm], 7)

P(
    "<b>Interpretation:</b> Discount increased by approximately ₹81.23 per "
    "order, while GMV per order declined by approximately ₹34.44. Lower COGS "
    "per order offset approximately ₹26.17. The bridge reconciles the "
    "September-to-November contribution-margin change."
)

# ==========================================================
# PAGE 5 — PROMOTIONS
# ==========================================================

page()
heading("4. Promotion and Discount Economics")

P(
    "FEST50 accounted for 96,277 orders across October and November. "
    "The observed discount was approximately ₹150 per FEST50 order."
)
P(
    "Existing customers represented 67.31% of FEST50 orders. For existing "
    "customers, weighted average GMV per order declined from approximately "
    "₹429.57 in August–September to ₹386.56 in October–November."
)
P(
    "This is an association, not proof that FEST50 caused the decline. "
    "A holdout experiment is required to estimate incremental orders, "
    "retention and contribution."
)

subheading("Discount sensitivity — constant order volume")
scenario_table = [["Reduction/order", "Two-month gross saving", "Monthly equivalent"]]
for _, r in scenarios.iterrows():
    scenario_table.append([
        f'₹{r["discount_reduction_per_order_inr"]:,.0f}',
        money(r["two_month_gross_saving_inr"]),
        money(r["monthly_gross_saving_inr"])
    ])
add_table(scenario_table, [48*mm, 60*mm, 60*mm], 7)

P(
    "A ₹20 reduction per FEST50 order implies approximately ₹9.63 lakh in "
    "monthly gross discount reduction at observed volume. This is a "
    "sensitivity scenario, not guaranteed incremental profit."
)

# ==========================================================
# PAGE 6 — APP
# ==========================================================

page()
heading("5. App Version Conversion")

app_table = [["Version", "Sessions", "Orders placed", "Conversion"]]
for _, r in app.iterrows():
    app_table.append([
        str(r["app_version"]),
        f'{int(r["sessions"]):,}',
        f'{int(r["orders_placed"]):,}',
        f'{r["conversion_pct"]:.2f}%'
    ])
add_table(app_table, [35*mm, 48*mm, 48*mm, 35*mm], 8)

P(
    "Aggregate conversion was 10.23% for v4.9 and 7.73% for v5.0. "
    "However, the weighted within-city comparison shows a +0.74 percentage "
    "point difference in favour of v5.0. All seven city-level comparisons "
    "were positive in the supplied analysis."
)
P(
    "<b>Verdict:</b> Do not declare v5.0 a conversion failure or roll it back "
    "based solely on the aggregate result. City mix, rollout timing, device "
    "mix and user cohorts may confound the aggregate comparison. Run a "
    "controlled rollout and examine the funnel."
)

# ==========================================================
# PAGE 7 — STORE OPERATIONS
# ==========================================================

page()
heading("6. Store Delivery Operations")

P(
    "B03 recorded 2,128 late orders out of 3,102 delivered orders in November, "
    "a late-delivery rate of 68.60%. Most other stores were approximately "
    "5–7% late."
)
P(
    "The B03 weekly late-delivery rate increased sharply in the week beginning "
    "7 September 2026: 415 late orders out of 745, or 55.70%. It remained "
    "above 50% thereafter."
)
P(
    "<b>Verdict:</b> This is a sustained structural anomaly. Investigate "
    "staffing, picker capacity, order batching, inventory availability, "
    "dispatch processes and delivery radius. The dataset identifies the "
    "timing of the change but does not prove its cause."
)
P(
    "B03's November contribution margin was negative for both late and "
    "on-time orders. Late orders averaged -₹79.08 CM, compared with "
    "-₹65.84 for on-time orders. Service recovery alone will not fix "
    "the store's underlying unit economics."
)

# ==========================================================
# PAGE 8 — REFUND INVESTIGATION
# ==========================================================

page()
heading("7. Hyderabad Refund-Risk Investigation")

P(
    "The investigation identified 123 linked customer accounts associated "
    "with four dominant candidate riders: RD1598, RD8567, RD9255 and RD6214."
)
P(
    "Across those 123 accounts, 3,070 refund records totalled ₹20,30,495.99. "
    "The four dominant riders account for 2,584 of those refund records "
    "and approximately ₹17,04,572.30."
)
P(
    "The four candidate riders had refund-order rates between approximately "
    "27.46% and 29.48%, compared with 3.00% for other riders in the "
    "comparison."
)
P(
    "<b>Verdict:</b> This is a high-priority suspected refund-abuse cluster, "
    "not proven fraud or collusion. The 123 accounts were linked to 28 riders "
    "in total. Review order evidence, refund reasons, delivery proof, device "
    "links and rider assignments before enforcement."
)

# ==========================================================
# PAGE 9 — MARKETING
# ==========================================================

page()
heading("8. Marketing Efficiency")

story.append(Image(str(cac_chart), width=165*mm, height=75*mm))

cac_table = [["Channel", "October spend", "New customers", "CAC"]]
for _, r in cac.iterrows():
    cac_table.append([
        str(r["channel"]),
        money(r["total_spend"]),
        f'{int(r["new_customers"]):,}',
        money(r["cac"])
    ])
add_table(cac_table, [35*mm, 48*mm, 42*mm, 42*mm], 7)

P(
    "Influencer CAC was approximately ₹3,711, compared with referral CAC "
    "of approximately ₹116. This is a major efficiency gap in attributed CAC."
)
P(
    "<b>Verdict:</b> Do not immediately move all influencer budget into referral. "
    "Test incremental CAC, referral capacity, customer quality and 30/60-day "
    "contribution before reallocating at scale."
)

# ==========================================================
# PAGE 10 — 90 DAY PLAN
# ==========================================================

page()
heading("9. Ranked 90-Day Turnaround Plan")

plan_table = [["Priority", "Initiative", "Timeline", "Owner", "Success measure"]]

for _, r in action_plan.iterrows():
    plan_table.append([
        str(r["priority"]),
        str(r["initiative"]),
        str(r["timeline"]),
        str(r["owner"]),
        str(r["kpi"])
    ])

add_table(plan_table, [13*mm, 39*mm, 25*mm, 38*mm, 55*mm], 6)

subheading("Estimated monthly financial impact")

impact_table = [["Initiative", "Financial impact and qualification"]]

financial_impact = {
    "FEST50 discount control":
        "₹9.63 lakh/month gross discount reduction at ₹20/order reduction, assuming constant order volume.",
    "B03 delivery recovery":
        "Not yet quantified in rupees. A 50% late-rate scenario represents 577 fewer late orders.",
    "Hyderabad refund investigation":
        "₹2.54 lakh/month historical refund exposure; recoverable savings are unverified.",
    "Marketing CAC reallocation":
        "To be quantified through incremental CAC and 30/60-day contribution tests.",
    "App v5.0 conversion investigation":
        "To be quantified through controlled conversion and contribution-per-session tests."
}

for _, r in action_plan.iterrows():
    initiative = str(r["initiative"])
    impact_table.append([
        initiative,
        financial_impact.get(initiative, "To be quantified after validation.")
    ])

add_table(impact_table, [48*mm, 122*mm], 6)
subheading("Execution principles")
bullet("Days 1–30: control discount exposure, investigate B03 and open refund-risk cases.")
bullet("Days 31–60: test acquisition-channel incrementality and referral scalability.")
bullet("Days 31–90: diagnose app conversion by city, device and funnel stage.")
bullet("Review contribution margin, not GMV alone, in weekly operating reviews.")
bullet("Use holdout groups and pre-agreed success thresholds for experiments.")

# ==========================================================
# PAGE 11 — FINANCIAL SCENARIOS
# ==========================================================

page()
heading("10. Financial Impact and Scenario Discipline")

P(
    "The discount scenario provides a gross reduction opportunity of "
    "approximately ₹9.63 lakh per month for a ₹20 reduction per FEST50 order, "
    "assuming observed order volume remains constant."
)
P(
    "B03 late-rate scenarios show that reducing the November late rate from "
    "68.60% to 50% would correspond to approximately 577 fewer late orders "
    "at the observed volume. These are operational scenario counts, not "
    "realised savings."
)
P(
    "Marketing reallocation scenarios use observed October attributed CAC. "
    "They do not establish that referral can scale without CAC inflation "
    "or that customers acquired through each channel have equal lifetime value."
)
P(
    "<b>Financial reporting rule:</b> Do not book these scenario values as "
    "forecast profit. Validate realised impact through experiments and "
    "post-change contribution reporting."
)

# ==========================================================
# PAGE 12 — METHODOLOGY AND LIMITATIONS
# ==========================================================

page()
heading("11. Methodology, Assumptions and Limitations")

bullet("All timestamps ending in UTC were converted to IST for business-date analysis.")
bullet("Weeks use Monday as the start of the week.")
bullet("Exact duplicate order rows were removed; QA customer accounts and lab store S000 were excluded.")
bullet("Only delivered orders were used for delivered-order financial analysis; cancelled orders were excluded.")
bullet("The POS audit identified a likely 100x unit inconsistency affecting GMV, discount and delivery fee at P01, P02 and P03 from 15 September. The three fields were divided by 100 for 20,514 orders. This is an evidence-based inference, not independently confirmed by migration logs.")
bullet("Refund amounts were retained in rupees, consistent with the case instructions.")
bullet("Contribution margin follows the supplied case model: net revenue less COGS, rider payout, packaging, payment fees and refunds.")
bullet("App conversion uses app_sessions_daily, not order counts from the transactional order table.")
bullet("Current picker counts are point-in-time values and were not treated as historical staffing.")
bullet("The refund-risk analysis identifies associations and anomalies; it does not prove fraudulent conduct.")
bullet("Marketing CAC is attributed spend divided by attributed new signups; it is not incremental CAC or LTV-adjusted CAC.")
bullet("Scenario estimates assume stated conditions and must not be interpreted as realised savings.")

subheading("Reproducibility")
P(
        "The public GitHub repository contains the analysis scripts and documentation. "
        "Derived datasets and detailed evidence files are retained separately and are "
        "not publicly distributed. The report should be read together with the official "
        "challenge data and documented assumptions."
)

P(
    "<b>End of report — Kirana10 Hack4Hack Analytics Challenge 2026.</b>"
)

# -------------------------
# PDF build
# -------------------------

def add_page_number(canvas, doc):
    canvas.saveState()
    canvas.setFont("ArialUnicode", 8)
    canvas.setFillColor(colors.HexColor("#667788"))
    canvas.drawString(18*mm, 10*mm, "Kirana10 | Hack4Hack Analytics Challenge 2026")
    canvas.drawRightString(192*mm, 10*mm, f"Page {doc.page}")
    canvas.restoreState()

doc = SimpleDocTemplate(
    str(PDF_PATH),
    pagesize=A4,
    rightMargin=17*mm,
    leftMargin=17*mm,
    topMargin=15*mm,
    bottomMargin=18*mm,
    title="Kirana10 Board Performance Report",
    author="Hack4Hack Analytics Challenge Submission"
)

doc.build(
    story,
    onFirstPage=add_page_number,
    onLaterPages=add_page_number
)

print("\nBOARD REPORT GENERATED")
print("PDF:", PDF_PATH)
print("Charts saved in:", REPORTS)
print("Report size:", PDF_PATH.stat().st_size, "bytes")


