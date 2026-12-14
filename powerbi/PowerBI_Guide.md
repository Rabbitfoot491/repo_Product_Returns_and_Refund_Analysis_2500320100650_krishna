# Power BI Guide — Product Returns and Refund Analysis (P12)

> **No `.pbix` file is included in this repository.** A `.pbix` is a binary
> file that can only be produced by Power BI Desktop; it cannot be generated
> by a script, and no fake `.pbix` has been created. Follow the steps below
> in Power BI Desktop to build it from `data/clean/*.csv`. The finished file
> should be saved as `PowerBI/Product_Returns_Refund_Analysis.pbix` (that
> folder is not in the repo; the `.pbix` is git-ignored).

## 1. Load the data (click by click)

1. Open Power BI Desktop → **Home → Get Data → Text/CSV**.
2. Load, in this order: `data/clean/products.csv`, `customers.csv`,
   `orders.csv`, `order_items.csv`, `returns.csv`. For each file click
   **Load** (check the preview shows the right headers first).
3. Rename the queries in the Queries pane to `dim_product`, `dim_customer`,
   `fact_orders`, `fact_order_items`, `fact_returns`.

## 2. Build the date table (Power Query)

1. **Home → Transform Data** to open Power Query.
2. **Home → New Source → Blank Query** → rename it `dim_date`.
3. In the formula bar enter:
   `= List.Dates(#date(2025,1,1), 365, #duration(1,0,0,0))`
   then **To Table**, rename the column `date_key`, change its type to Date.
4. Add columns (**Add Column → Custom Column**):
   - `year` = `Date.Year([date_key])`
   - `month` = `Date.Month([date_key])`
   - `month_name` = `Date.ToText([date_key], "MMMM")`
   - `quarter` = `Date.QuarterOfYear([date_key])`
5. **Close & Apply**.

## 3. Set the relationships (Model view)

In **Model view**, drag to create these relationships (all single-direction,
many-to-one, from fact to dimension):

| From | To |
|---|---|
| `fact_orders[customer_id]` | `dim_customer[customer_id]` |
| `fact_orders[order_date]` | `dim_date[date_key]` |
| `fact_order_items[order_id]` | `fact_orders[order_id]` |
| `fact_order_items[product_id]` | `dim_product[product_id]` |
| `fact_returns[order_item_id]` | `fact_order_items[order_item_id]` |
| `fact_returns[order_id]` | `fact_orders[order_id]` |
| `fact_returns[return_date]` | `dim_date[date_key]` — set this one **inactive** (there can be only one active date relationship per fact table; activate it with `USERELATIONSHIP` when needed) |

## 4. Mark the date table

Right-click `dim_date` in the Fields pane → **Mark as date table** →
choose `date_key`. This makes time-intelligence (monthly trend) work
correctly.

## 5. DAX measures

Create each measure by right-clicking `fact_order_items` → **New measure**.
One-line explanation after each measure.

```dax
Total Gross Sales = SUM(fact_order_items[line_total])
-- Total value of everything sold, before refunds.

Total Refund Amount = SUM(fact_returns[refund_amount])
-- Money actually refunded to customers.

Net Sales = [Total Gross Sales] - [Total Refund Amount]
-- Sales kept after refunds.

Total Order Lines = COUNTROWS(fact_order_items)
-- Number of order lines sold.

Returned Lines = COUNTROWS(fact_returns)
-- Number of order lines that came back.

Return Rate Lines % = DIVIDE([Returned Lines], [Total Order Lines]) * 100
-- Share of sold lines that were returned.

Returned Orders = DISTINCTCOUNT(fact_returns[order_id])
-- Orders with at least one return.

Return Rate Orders % = DIVIDE([Returned Orders], DISTINCTCOUNT(fact_orders[order_id])) * 100
-- Share of orders affected by a return.

Refund % of Sales = DIVIDE([Total Refund Amount], [Total Gross Sales]) * 100
-- Refunds as a percentage of gross sales.

Avg Days to Return = AVERAGEX(fact_returns,
    DATEDIFF(RELATED(fact_orders[order_date]), fact_returns[return_date], DAY))
-- Average days between the order date and the return date.
```

## 6. Verify

Compare the Power BI cards with `reports/kpis.json`: Gross Sales
₹17,458,217.94, Refund ₹1,094,361.32, Return Rate (lines) 8.57%,
Return Rate (orders) 12.56%. If any figure differs, check the
relationships in step 3 first — a wrong join is the usual cause.
