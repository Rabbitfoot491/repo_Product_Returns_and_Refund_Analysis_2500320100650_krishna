# Final Report — Product Returns and Refund Analysis (P17)

**Student:** Krishna — **Roll No.:** 2500320100650 — **B.Tech 2nd Year, ABES**
— **Project No. 4** — **Data period:** 1 January – 31 December 2025

> Every number in this report comes from `reports/kpis.json`,
> `reports/data_quality_log.csv`, `reports/sql_outputs/` or
> `reports/test_results.csv`. No figure has been invented.

## Abstract

This project analyses product returns and refunds for a retail business
over the full year 2025, using an original synthetic dataset (seed 42).
From 4,994 orders and 7,539 order lines, gross sales were ₹17,458,217.94
and refunds totalled ₹1,094,361.32 (6.27% of gross sales), leaving net
sales of ₹16,363,856.62. The return rate was 8.57% of order lines and
12.56% of orders. Footwear (12.89%) and Fashion (11.83%) returned far
more than Beauty & Personal Care (4.80%), and Size/Fit issue was the
single biggest reason (162 returns, 25.08% of all returns). The pipeline
— generation, cleaning, SQL star schema, KPIs, notebook, Streamlit app,
Power BI guide and Excel workbook — is fully reproducible, and all 25
automated pipeline tests pass.

## Problem

Returns cost a retailer twice: the sale is lost and the return itself
must be inspected, restocked and refunded. The business questions were:
(1) what is the overall return rate and refund cost; (2) which categories
and regions return most; (3) what are the top 5 return reasons and their
refund cost; (4) which products return most; (5) how does the return
rate change month by month, and how long do customers wait before
returning? See `docs/Problem_Statement.md`.

## Data and cleaning

The dataset is synthetic and original: 120 products in 6 categories,
1,500 customers in 5 regions, 5,000 orders, ~7,500 order lines and 646
returns after cleaning. Deliberate data-quality problems were injected
into `data/raw` only and are documented in `docs/Data_Dictionary.md`.

| Table | Raw rows | Clean rows | Main change |
|---|---|---|---|
| products | 125 | 120 | 5 duplicates dropped |
| customers | 1,505 | 1,500 | 5 duplicates dropped |
| orders | 5,000 | 4,994 | 6 invalid dates dropped |
| order_items | 7,557 | 7,539 | 10 duplicates + 8 lines of dropped orders |
| returns | 675 | 646 | 10 duplicates, 4 invalid dates, 15 orphans dropped |

Cleaning rules and row counts (full log: `reports/data_quality_log.csv`):

| Rule | Rows affected |
|---|---|
| Drop exact duplicate rows (all tables) | 30 |
| Fix inconsistent category text (case/whitespace) | 40 |
| Fill missing region with 'Unknown' | 15 |
| Fill missing unit_price with category median | 5 |
| Fill missing discount_pct with 0 | 20 |
| Fill missing refund_status with 'Pending' | 10 |
| Fix invalid quantity (≤ 0 → 1, recompute line_total) | 8 |
| Drop invalid-date orders (+ their order lines) | 6 + 8 |
| Drop invalid-date returns | 4 |
| Drop orphan returns (no matching order line) | 15 |

## Design

A star schema (SQLite, `sql/schema.sql`): dimensions `dim_product`,
`dim_customer`, `dim_date`; facts `fact_orders`, `fact_order_items`,
`fact_returns`, with primary keys, foreign keys and CHECK constraints
(`quantity > 0`, `discount_pct` 0–100, `refund_amount >= 0`). The ER
diagram is described in `docs/ER_Diagram.md` (draw.io instructions +
Mermaid). Oracle differences are listed in `sql/oracle_notes.md`.

## Implementation

Four Python scripts run in order: `src/01_generate_data.py` (seed 42),
`src/02_clean_data.py`, `src/03_load_db.py` (builds `data/returns.db`,
runs 8 SQL queries, saves `reports/sql_outputs/*.csv`), and
`src/04_analysis.py` (writes `reports/kpis.json` and 4 charts). A
notebook (`notebooks/Analysis.ipynb`, executed with 0 errors), a
Streamlit dashboard (`app/streamlit_app.py`, verified HTTP 200), a Power
BI guide and 3-page layout (`powerbi/`), and an Excel workbook with 7
sheets and 2 charts (`reports/Product_Returns_Refund_Analysis.xlsx`)
were built on the same cleaned data. Tests are in
`tests/test_pipeline.py`.

## Results

| KPI | Value |
|---|---|
| Total orders | 4,994 |
| Total order lines | 7,539 |
| Total gross sales | ₹17,458,217.94 |
| Total refund amount | ₹1,094,361.32 |
| Net sales | ₹16,363,856.62 |
| Returned lines | 646 |
| Returned orders | 627 |
| Return rate — lines | 8.57% |
| Return rate — orders | 12.56% |
| Refund as % of gross sales | 6.27% |
| Average days, order to return | 10.72 |
| Orphan returns | 15 |

**Return rate by category:** Footwear 12.89% (160/1,241 lines,
₹247,392.74 refunded), Fashion 11.83% (147/1,243, ₹204,289.93),
Sports & Fitness 7.95% (104/1,308, ₹191,341.33), Electronics 7.48%
(91/1,217, ₹265,509.31 — the largest refund bill despite a mid-range
rate, because electronics are expensive), Home & Kitchen 6.56%
(84/1,281, ₹143,102.77), Beauty & Personal Care 4.80% (60/1,249,
₹42,725.24).

**Return rate by region:** North 9.96% (146/1,466), Central 9.20%
(155/1,684), West 8.33% (126/1,513), South 7.68% (110/1,433), East
7.51% (103/1,371); "Unknown" region (missing region filled in cleaning)
8.33% (6/72).

**Top 5 return reasons:** Size/Fit issue 162 (25.08%, ₹245,956.44),
Quality not as expected 119 (18.42%, ₹162,357.14), Changed mind 94
(14.55%, ₹127,234.21), Defective/Damaged 90 (13.93%, ₹173,635.74),
Late delivery 64 (9.91%, ₹145,513.86). The remaining reasons were
Missing parts/accessories 62 and Wrong item delivered 55.

**Top 5 products by return rate (≥ 20 lines):** ModaWear Fashion
Model 06 (P026) 24.14% (14/58), UrbanSole Footwear Model 05 (P105)
23.44% (15/64), UrbanSole Footwear Model 13 (P113) 21.43% (12/56),
UrbanSole Footwear Model 09 (P109) 20.83% (15/72), StepUp Footwear
Model 16 (P116) 20.00% (7/35).

**Monthly trend:** the return rate ranged from 6.24% (November, 35
returns) to 10.15% (June, 60 returns); February was 9.93% and
September 7.53%. No steady upward or downward trend is visible across
the year — the rate stays between about 6% and 10% every month.

**Refund status:** Full 394 returns (₹914,090.39), Partial 119
(₹171,260.23), Pending 68 (₹9,010.70), Not refunded 65 (₹0.00).
Return status: Approved 516, Rejected 66, Pending 64.

## Insights and recommendations

1. **Fix size and fit first.** Size/Fit issue is 25.08% of all returns
   and the two worst categories are Footwear (12.89%) and Fashion
   (11.83%). Add detailed size charts, fit notes and customer photos
   for those categories.
2. **Review the worst products individually.** The top 5 products
   return at 20–24%, roughly three times the overall 8.57% rate;
   check their listings, sizing and quality before reordering.
3. **Electronics cost the most per return.** Its refund bill
   (₹265,509.31) is the largest of any category even though its rate
   is only 7.48% — tighten damage checks and packaging for
   electronics, where Defective/Damaged and Missing parts/accessories
   dominate.
4. **Look at the North region.** At 9.96% it returns more than the
   East (7.51%); check delivery partners and delivery times there —
   Late delivery alone caused 64 returns costing ₹145,513.86.
5. **Chase pending refunds and block orphan returns.** 68 refunds are
   still Pending, and 15 returns arrived with no matching order line;
   a return without an order line must never be paid.

## Testing

`tests/test_pipeline.py` ran 25 checks and **25/25 passed**
(`reports/test_results.csv`): no duplicate keys in any table; no
missing required fields; quantities, discounts and refund amounts in
valid ranges; return dates on/after order dates (1–20 days); every fact
row matches a dimension row; Python totals equal SQL totals exactly
(gross sales ₹17,458,217.94, refunds ₹1,094,361.32, 7,539 lines,
646 returns); the return rate of 5 products was hand-checked and
matched; orphan returns in the log, the orphan file and the KPIs all
agree at 15.

## Limitations

- The data is synthetic (seed 42): patterns are designed, not observed,
  so findings describe the synthetic business, not a real retailer.
- No `.pbix` file is included — a `.pbix` can only be built in Power BI
  Desktop; the guide in `powerbi/PowerBI_Guide.md` gives the exact steps.
- "Average days to refund" is proxied by days from order to return
  (10.72 days) because the data has no separate refund-paid date.
- The 10 returns whose missing `refund_status` was filled as "Pending"
  kept their generated refund amounts, so the Pending group shows
  ₹9,010.70 of refunds; in production a Pending refund should show ₹0
  until paid.
- The Streamlit app and notebook were verified on this machine; the
  Power BI report itself was not built or opened here (no Power BI
  Desktop on this VM).

## Conclusion

The project answered all five business questions with checked numbers:
returns take 6.27% of gross sales, affect 12.56% of orders, concentrate
in Footwear and Fashion for size/fit reasons, and peak in June at
10.15%. The pipeline is reproducible from a clean state, the Python and
SQL totals agree exactly, and every data-quality problem is logged —
so the same analysis can be rerun or extended (for example with real
data) without rework.

## References

- ABES B.Tech 2nd-year Data Analytics Project List, Project No. 4
  (Product Returns and Refund Analysis) — acceptance criteria and
  deliverables.
- Complete Data Analytics Prompt Pack P1–P17 — project structure
  (problem statement through final report).
- Project repository: https://github.com/Rabbitfoot491/repo_Product_Returns_and_Refund_Analysis_2500320100650_krishna.git
  (local commits only in this build; not pushed — no GitHub
  authentication was available on this machine).
