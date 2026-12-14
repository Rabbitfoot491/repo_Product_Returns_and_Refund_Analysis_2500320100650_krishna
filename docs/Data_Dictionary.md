# Data Dictionary (P5)

Source: original synthetic dataset, seed 42, period 2025-01-01 to
2025-12-31. The same table is available as `docs/Data_Dictionary.xlsx`.
"Raw" counts are after generation and before cleaning; "Clean" counts are
after `src/02_clean_data.py`. See `reports/data_quality_report.md` for
what was injected and fixed.

## products — 120 rows raw (125 with duplicates) → 120 clean

| Column | Type | Description | Example / values |
|---|---|---|---|
| product_id | TEXT (PK) | Unique product code | P001 |
| product_name | TEXT | Brand + category + model | NovaTech Electronics Model 01 |
| category | TEXT | Product category (6 values) | Electronics, Fashion, Home & Kitchen, Beauty & Personal Care, Sports & Fitness, Footwear |
| brand | TEXT | Brand name | NovaTech, UrbanVogue, HomeNest |
| unit_price | REAL (₹) | Catalogue price, > 0 | 199.00–4,999.00 |

## customers — 1,500 rows raw (1,505 with duplicates) → 1,500 clean

| Column | Type | Description | Example / values |
|---|---|---|---|
| customer_id | TEXT (PK) | Unique customer code | C0001 |
| customer_name | TEXT | Synthetic Indian name | Aarav Sharma |
| region | TEXT | Customer region (5 + Unknown after cleaning) | North, South, East, West, Central |
| city | TEXT | City within the region | Delhi, Bengaluru, Mumbai |
| signup_date | DATE | Signup date in 2025 | 2025-03-14 |

## orders — 5,000 rows → 4,994 clean (6 invalid dates dropped)

| Column | Type | Description | Example / values |
|---|---|---|---|
| order_id | TEXT (PK) | Unique order code | O00001 |
| customer_id | TEXT (FK → customers) | Who placed the order | C0042 |
| order_date | DATE | Order date in 2025 | 2025-06-21 |
| channel | TEXT | Sales channel | Online, Mobile App, Store |
| payment_method | TEXT | How the order was paid | UPI, Card, Net Banking, COD |

## order_items — 7,547 rows raw (7,557 with duplicates) → 7,539 clean

| Column | Type | Description | Example / values |
|---|---|---|---|
| order_item_id | TEXT (PK) | Unique order-line code | OI00001 |
| order_id | TEXT (FK → orders) | Parent order | O00001 |
| product_id | TEXT (FK → products) | Product sold | P001 |
| quantity | INTEGER | Units in the line, > 0 after cleaning | 1–3 |
| unit_price | REAL (₹) | Price charged per unit | 999.00 |
| discount_pct | REAL | Discount %, 0–100 | 0, 5, 10, 15, 20 |
| line_total | REAL (₹) | quantity × unit_price × (1 − discount/100) | 1,798.20 |

## returns — 660 rows raw (675 with duplicates) → 646 clean

| Column | Type | Description | Example / values |
|---|---|---|---|
| return_id | TEXT (PK) | Unique return code | R0001 |
| order_item_id | TEXT (FK → order_items) | Returned order line | OI00001 |
| order_id | TEXT (FK → orders) | Parent order | O00001 |
| return_date | DATE | Return date = order date + 2–20 days | 2025-06-28 |
| return_reason | TEXT | Why it was returned (7 values) | Size/Fit issue, Defective/Damaged, Quality not as expected, Changed mind, Late delivery, Wrong item delivered, Missing parts/accessories |
| return_status | TEXT | Return decision | Approved, Rejected, Pending |
| refund_status | TEXT | Refund outcome | Full, Partial, Pending, Not refunded |
| refund_amount | REAL (₹) | Money actually refunded (0 if Pending / Not refunded) | 0.00–4,500.00 |

## Injected data-quality problems (raw only)

| Problem | Where | Count |
|---|---|---|
| Exact duplicate rows | products 5, customers 5, order_items 10, returns 10 | 30 |
| Missing values | customers.region 15, products.unit_price 5, order_items.discount_pct 20, returns.refund_status 10 | 50 |
| Inconsistent category casing / whitespace | products.category | 40 rows targeted |
| Invalid quantities (0 or −1) | order_items.quantity | 8 |
| Invalid dates | orders.order_date 6, returns.return_date 4 | 10 |
| Orphan returns (no matching order_item_id) | returns | 15 |

Cleaning removed 30 duplicates, 15 orphans, 4 invalid-date returns and
6 invalid-date orders (+ 8 order lines belonging to those orders), and
fixed the remaining issues in place. Full per-rule counts:
`reports/data_quality_log.csv`.
