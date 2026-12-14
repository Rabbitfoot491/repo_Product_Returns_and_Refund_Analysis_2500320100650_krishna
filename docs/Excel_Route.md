# Excel Route — Product Returns and Refund Analysis (P14)

Two ways to use Excel here: (A) the ready-made workbook
`reports/Product_Returns_Refund_Analysis.xlsx`, built by
`src/06_build_excel.py` from the cleaned data; (B) the manual Power Query
route below, which reproduces the same cleaning and pivots by hand.

## A. The supplied workbook

Sheets: `KPIs` (headline figures), `By_Category`, `By_Region`,
`By_Reason`, `Monthly`, `Top_Products`, plus `Raw_Summary` (row counts
per cleaned table). It contains a bar chart (return rate by category)
and a line chart (monthly return rate). It is a real `.xlsx` — not a
`.pbix` and not a screenshot.

## B. Manual route in Excel (Power Query)

1. **Data → Get Data → From File → From Text/CSV** — load the five
   `data/raw/*.csv` files. For each, **Transform Data** (not Load).
2. **Remove duplicates:** select all columns → **Home → Remove Rows →
   Remove Duplicates**.
3. **Fix text:** select `category` → **Transform → Format → Trim**,
   then **Capitalize Each Word**; repeat for `region`.
4. **Replace errors / missing values:** select `discount_pct` →
   **Transform → Replace Values** (blank → 0); select `region` →
   replace blank with `Unknown`; select `unit_price` → **Transform →
   Replace Errors** with the category median (compute it first with
   **Transform → Group By** on category, median of `unit_price`).
5. **Fix quantities:** filter `quantity <= 0`, replace with 1, and
   recompute `line_total = quantity * unit_price * (1 - discount_pct/100)`
   as a custom column.
6. **Fix dates:** change `order_date` / `return_date` type to Date;
   rows that become errors are invalid dates — remove them
   (**Remove Errors**) and note the count.
7. **Orphan returns:** **Home → Merge Queries** `returns` with
   `order_items` on `order_item_id`, join kind **Left Anti** — the
   result is the orphan list; remove those rows from `returns`.
8. **Close & Load** each query to a worksheet.

## C. Pivot tables (Insert → PivotTable, from the cleaned tables)

| Pivot | Rows | Values | Purpose |
|---|---|---|---|
| Return rate by category | `category` | Count of `order_item_id`; count of returns (add `returns` via a relationship on `order_item_id`, or a `COUNTIF` helper) | Cross-check against `By_Category` in the supplied workbook |
| Returns by reason | `return_reason` | Count of `return_id`; Sum of `refund_amount` | Top 5 reasons |
| Monthly trend | `order_date` grouped by month | Count of returns; return rate | Monthly chart |
| Returns by region | `region` | Count of returns; Sum of `refund_amount` | Regional comparison |

Add a **dashboard sheet** with slicers (Insert → Slicer: Category,
Region, Return reason) linked to the pivots, and paste the two charts
from the supplied workbook (or rebuild them from the pivots).

## D. Cross-check formulas (must match `reports/kpis.json`)

| Check | Formula (adjust ranges to your sheets) | Expected result |
|---|---|---|
| Gross sales | `=SUM(order_items!G:G)` (line_total column) | ₹17,458,217.94 |
| Total refunds | `=SUM(returns!H:H)` (refund_amount column) | ₹1,094,361.32 |
| Net sales | `=gross - refunds` | ₹16,363,856.62 |
| Return rate (lines) | `=COUNTA(returns!A:A)-1` divided by `=COUNTA(order_items!A:A)-1` | 8.57% |
| Refund % of sales | `=refunds / gross` | 6.27% |
| Orphan returns | count of the Left-Anti merge in step B7 | 15 |

If any check differs, the cleaning step — not the formula — is usually
wrong: re-check duplicates, orphans and invalid dates first.
