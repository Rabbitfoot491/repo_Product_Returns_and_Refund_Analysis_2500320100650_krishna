# Power BI Report Layout — Product Returns and Refund Analysis (P13)

3 pages, built in Power BI Desktop following `PowerBI_Guide.md`.
Slicers are shared across pages (sync slicers: Category, Region, Month).

## Page 1 — Overview

| Visual | Shows | Fields / measure |
|---|---|---|
| 4 KPI cards (top row) | Gross Sales, Refund Amount, Net Sales, Return Rate (lines) % | `[Total Gross Sales]`, `[Total Refund Amount]`, `[Net Sales]`, `[Return Rate Lines %]` |
| Line chart | Monthly return rate (%) | X: `dim_date[month_name]` (sorted by month), Y: `[Return Rate Lines %]` |
| Bar chart | Returns by reason | Y: `fact_returns[return_reason]`, X: count of returns |
| Donut chart | Refund status split | `fact_returns[refund_status]`, `[Returned Lines]` |
| Slicers (left) | Category, Region, Month | `dim_product[category]`, `dim_customer[region]`, `dim_date[month_name]` |

## Page 2 — Region / Product

| Visual | Shows | Fields / measure |
|---|---|---|
| Bar chart | Return rate % by category | `dim_product[category]`, `[Return Rate Lines %]` |
| Bar chart | Return rate % by region | `dim_customer[region]`, `[Return Rate Lines %]` |
| Table | Top products by return rate | Product, category, order lines, returned lines, `[Return Rate Lines %]` — filter: order lines ≥ 20, top 10 by return rate |
| Map / filled map (optional) | Returns by region | `dim_customer[region]`, `[Returned Lines]` — use only if the region names map cleanly; otherwise use the bar chart |
| Drill-through | Product detail: right-click a product in the table → drill through to the Returns detail page (see below) | Drill-through field: `dim_product[product_id]` |

**Drill-through page (hidden):** "Product detail" — a table of that
product's returns (return date, reason, refund status, refund amount) plus
its return rate card. It is reached only by drilling through from Page 2,
so it does not count as a fourth main page.

## Page 3 — Returns & Discounts

| Visual | Shows | Fields / measure |
|---|---|---|
| Matrix | Returns by category × reason | Rows: category, Columns: return reason, Values: `[Returned Lines]` |
| Bar chart | Refund amount by reason | `fact_returns[return_reason]`, `[Total Refund Amount]` |
| Clustered column chart | Gross sales vs refund amount by month | X: month, Y: `[Total Gross Sales]` and `[Total Refund Amount]` |
| Card | Average days to return | `[Avg Days to Return]` (expected ≈ 10.7 days) |
| Slicers | Return reason, refund status | `fact_returns[return_reason]`, `fact_returns[refund_status]` |

## Formatting tips

- One accent colour for returns/refunds (e.g. a muted red/orange) and one
  neutral colour for sales (e.g. dark blue/grey); do not use a different
  colour per bar unless the colour means something.
- Show percentages with 2 decimal places; show money with 2 decimals and
  the ₹ symbol.
- Put the KPI cards in the same size and order on every page header.
- Sort months chronologically (sort `month_name` by `month`), never
  alphabetically.
- Add a footer text box on each page: "Synthetic data (seed 42), 2025.
  Source: data/clean/*.csv".
