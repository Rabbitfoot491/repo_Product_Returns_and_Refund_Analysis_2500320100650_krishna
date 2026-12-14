# Data Quality Report

Dataset: original synthetic data, seed 42, 2025. Raw files in `data/raw/`,
cleaned files in `data/clean/`. The per-rule counts below are from
`reports/data_quality_log.csv` (produced by `src/02_clean_data.py`).

## Row counts

| Table | Raw rows (incl. duplicates) | Clean rows | Change |
|---|---|---|---|
| products | 125 | 120 | −5 duplicates |
| customers | 1,505 | 1,500 | −5 duplicates |
| orders | 5,000 | 4,994 | −6 invalid dates |
| order_items | 7,557 | 7,539 | −10 duplicates, −8 lines of dropped orders |
| returns | 675 | 646 | −10 duplicates, −4 invalid dates, −15 orphans |

## What was injected into data/raw (and only there)

| Problem | Count |
|---|---|
| Exact duplicate rows (products 5, customers 5, order_items 10, returns 10) | 30 |
| Missing values (region 15, unit_price 5, discount_pct 20, refund_status 10) | 50 |
| Inconsistent category casing / whitespace | 40 rows |
| Invalid quantities (0 or −1) | 8 |
| Invalid dates (orders 6, returns 4) | 10 |
| Orphan returns (no matching order_item_id) | 15 |

## What cleaning did (from data_quality_log.csv)

| Issue | Rule applied | Rows affected |
|---|---|---|
| duplicate_rows_products | Drop exact duplicate rows, keep first occurrence | 5 |
| duplicate_rows_customers | Drop exact duplicate rows, keep first occurrence | 5 |
| duplicate_rows_orders | Drop exact duplicate rows, keep first occurrence | 0 |
| duplicate_rows_order_items | Drop exact duplicate rows, keep first occurrence | 10 |
| duplicate_rows_returns | Drop exact duplicate rows, keep first occurrence | 10 |
| inconsistent_text_category | Strip whitespace and standardise case (title case) | 40 |
| inconsistent_text_region | Strip whitespace and standardise case | 0 |
| inconsistent_text_city | Strip whitespace and standardise case | 0 |
| inconsistent_text_return_reason | Strip whitespace and standardise case | 0 |
| inconsistent_text_return_status | Strip whitespace and standardise case | 0 |
| inconsistent_text_refund_status | Map to canonical values (Full/Partial/Pending/Not refunded) | 0 |
| missing_customers_region | Fill missing region with 'Unknown' | 15 |
| missing_products_unit_price | Fill missing unit_price with category median | 5 |
| missing_order_items_discount_pct | Fill missing discount_pct with 0 | 20 |
| missing_returns_refund_status | Fill missing refund_status with 'Pending' | 10 |
| invalid_quantity_order_items | Set quantity ≤ 0 to 1 and recompute line_total | 8 |
| invalid_date_orders | Drop orders with unparseable order_date | 6 |
| order_items_of_invalid_date_orders | Drop order_items of dropped invalid-date orders | 8 |
| invalid_date_returns | Drop returns with unparseable return_date | 4 |
| orphan_returns | Drop returns with no matching order_item_id | 15 |

Notes:

- The 15 "Unknown" region customers account for 72 order lines, 6 returns
  and ₹4,133.26 of refunds; they appear as a separate "Unknown" region in
  the analysis rather than being silently dropped.
- The 10 returns whose `refund_status` was missing were filled as
  "Pending"; their `refund_amount` values were kept as generated, which is
  why the Pending refund-status group in the KPIs shows ₹9,010.70 of
  refunds. In a production system a Pending refund should carry a refund
  amount of 0 until it is paid — this is a known limitation, listed in the
  final report.
- The 8 order lines dropped with their invalid-date orders are logged on
  their own line; no other rows were dropped.
- Orphan returns are listed individually in `reports/orphan_returns.csv`
  (15 rows). They were excluded from every KPI and from the database,
  because a return with no order line must never be paid.

## Verification

After cleaning, `tests/test_pipeline.py` passes 25/25 checks: no duplicate
keys, no missing required fields, all quantities/discounts/refunds in
range, every fact row matches a dimension row, and Python totals equal
SQL totals exactly (gross sales ₹17,458,217.94; refunds ₹1,094,361.32).
