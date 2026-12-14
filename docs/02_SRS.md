# Software Requirements Specification — Product Returns and Refund Analysis (P3)

## 1. Introduction

### 1.1 Purpose
This SRS describes the software and analysis deliverables for the Product
Returns and Refund Analysis project: a reproducible Python/SQL pipeline,
a Jupyter notebook, a Streamlit dashboard, a Power BI guide and an Excel
workbook, built on a synthetic 2025 retail dataset.

### 1.2 Intended users
- **Student / analyst (Krishna):** builds and runs the pipeline, writes the report.
- **Faculty evaluator:** runs the 5-step instructions in the README, checks
  KPIs against `reports/kpis.json`, and verifies the tests pass.
- **Business reader (store manager):** reads the final report and the
  Power BI / Excel summaries to act on the findings.

### 1.3 Scope
Covered in the synopsis (`docs/01_Synopsis.md`). Real customer data, live
integrations and forecasting are out of scope.

## 2. Overall description

### 2.1 Users and assumptions
- The user has Python 3.10+ and can run the commands in the README.
- The dataset is synthetic (seed 42); results describe the synthetic
  business, not any real retailer.
- `refund_amount` is money actually refunded (Full = line total,
  Partial = 40–80% of line total, Pending / Not refunded = 0 in the data,
  except 10 rows whose missing `refund_status` was filled as "Pending"
  during cleaning — see the data-quality report).
- "Average days to refund" is proxied by average days from order date to
  return date, because the data has no separate refund-paid date.

### 2.2 Constraints
- No real or personal data may be used; no credentials are stored in the repo.
- No fake `.pbix` file: Power BI output is a build guide, not a binary.
- Every KPI number in docs must come from `reports/kpis.json`, the cleaning
  log or the test results — no invented numbers.

## 3. Functional requirements

| ID | Requirement | Priority |
|---|---|---|
| FR1 | Generate the synthetic dataset (seed 42) into `data/raw/` with the row counts in the data dictionary | High |
| FR2 | Clean raw data into `data/clean/` and write `reports/data_quality_log.csv` with issue, rule and rows affected for every fix | High |
| FR3 | Create the SQLite star schema (`dim_product`, `dim_customer`, `dim_date`, `fact_orders`, `fact_order_items`, `fact_returns`) with PK/FK/CHECK constraints | High |
| FR4 | Load cleaned data into SQLite and run 7+ SQL queries (JOIN, GROUP BY, CASE, window LAG), saving each result as CSV | High |
| FR5 | Compute all KPIs in `reports/kpis.json` and 4 labelled charts in `reports/charts/` | High |
| FR6 | Provide a Jupyter notebook with a markdown cell before every code cell, ending in insights that cite KPI numbers | High |
| FR7 | Provide a Streamlit app reading `data/clean`, with sidebar filters (category, region, return reason, month), 4 KPI cards and 3 charts | Medium |
| FR8 | Provide a Power BI click-by-click guide with DAX measures and a 3-page report layout | Medium |
| FR9 | Provide a real Excel workbook (openpyxl) with a KPI sheet, pivot-style summaries and at least 2 charts | Medium |
| FR10 | Provide `tests/test_pipeline.py` that prints PASS/FAIL per test and saves `reports/test_results.csv` | High |
| FR11 | Document the ER diagram (draw.io instructions + Mermaid) and the data dictionary (Markdown + Excel) | Medium |

## 4. Non-functional requirements

| ID | Requirement | How it is measured |
|---|---|---|
| NFR1 | Reproducibility: re-running the pipeline from a clean state gives identical KPIs | Delete generated outputs and rerun; `kpis.json` must be byte-identical except timestamps (none are stored) |
| NFR2 | Correctness: Python totals equal SQL totals | Test T5 in `tests/test_pipeline.py` compares gross sales / refund totals from CSV and SQLite; must PASS |
| NFR3 | Data integrity: no duplicate keys, no missing required fields, no orphan fact rows | Tests T1–T3, T6 in `tests/test_pipeline.py`; all must PASS |
| NFR4 | Usability: a new user can run the project in 5 steps | README 5-step instructions; verified by a clean end-to-end rerun |
| NFR5 | Transparency: every injected data-quality problem is documented and logged | `reports/data_quality_report.md` lists each problem with its count; log counts match the injected counts |

## 5. Data requirements

See `docs/Data_Dictionary.md` (and `docs/Data_Dictionary.xlsx`) for every
table, column, type and example value. Key rules: `quantity > 0`,
`discount_pct` 0–100, `refund_amount >= 0`, return dates 2–20 days after
the order date, every return must reference an existing order line
(orphans are dropped and listed in `reports/orphan_returns.csv`).

## 6. Acceptance criteria (Project No. 4, ABES list)

- Return rate per product and per category is correct (verified by the
  Python-vs-SQL test and by hand-checking 5 products).
- Top 5 return reasons are shown with counts and refund amounts.
- Orphan return rows are reported (count and file).
- At least 5 KPIs, 3 slicers/filters (Streamlit + Power BI layout), and a
  data-quality report are present; the repository is committed step by step.
