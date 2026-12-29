# Kirana10 Analytics Challenge 2026

## Project Overview
End-to-end business and financial analysis of the fictional Kirana10 grocery delivery business.

## Analysis Modules
- Data quality and cleaning
- POS migration anomaly investigation
- Monthly GMV and order trends
- Contribution margin and unit economics
- Promotion and discount analysis
- Customer retention
- Store delivery performance
- Refund-risk investigation
- App-version conversion
- Marketing acquisition costs
- 90-day business action plan

## Project Structure
- data/raw: Original challenge datasets
- data/processed: Cleaned datasets
- src: Python analysis scripts
- output: Generated intermediate results
- reports: Final board report and evidence

## Requirements
Python 3.11 or compatible version.
Install dependencies using: python -m pip install -r requirements.txt

## Input Data
Obtain the official challenge datasets and place these files in data/raw:
- orders.csv
- customers.csv
- stores.csv
- refunds.csv
- marketing_spend.csv
- app_sessions_daily.csv

## Execution
Run the numbered Python scripts from the project root in sequence, starting with 01_data_audit.py and ending with 28_generate_board_report.py. Scripts with numbers 18 are not part of this project.

## Methodology and Limitations
- UTC timestamps are converted to IST.
- Exact duplicate order rows are removed.
- QA accounts and lab store S000 are excluded.
- Delivered orders are used for delivered-order financial analysis.
- POS corrections are evidence-based inferences, not confirmed migration records.
- Refund-risk patterns are investigation signals, not proof of fraud.
- Marketing CAC is attributed CAC, not incremental or lifetime-value-adjusted CAC.
- Scenario estimates are sensitivities, not guaranteed savings.

## Data Protection
Raw challenge data and customer-level investigation extracts must not be published without authorization.

## Reproducibility
The Python scripts and documented assumptions allow the analysis to be regenerated using the official challenge datasets.

## Disclaimer
Kirana10 is a fictional case study. Findings are based on the supplied challenge data and stated analytical assumptions.
