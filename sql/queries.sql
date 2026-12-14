-- queries.sql — 7 business queries (SQLite; Oracle notes in oracle_notes.md)
-- Each query is separated by a line starting with "-- Qn:".
-- src/03_load_db.py splits on those markers, runs each query and saves
-- the result to reports/sql_outputs/qn_<name>.csv.

-- Q1: overall_kpis
SELECT COUNT(DISTINCT o.order_id) AS total_orders,
       COUNT(i.order_item_id) AS total_order_lines,
       ROUND(SUM(i.line_total), 2) AS total_gross_sales,
       ROUND(COALESCE(SUM(r.refund_amount), 0), 2) AS total_refund_amount,
       ROUND(SUM(i.line_total) - COALESCE(SUM(r.refund_amount), 0), 2) AS net_sales,
       ROUND(100.0 * COUNT(r.return_id) / COUNT(i.order_item_id), 2) AS return_rate_lines_pct,
       ROUND(100.0 * COUNT(DISTINCT r.order_id) / COUNT(DISTINCT o.order_id), 2) AS return_rate_orders_pct
FROM fact_orders o
JOIN fact_order_items i ON i.order_id = o.order_id
LEFT JOIN fact_returns r ON r.order_item_id = i.order_item_id;

-- Q2: return_rate_by_category
SELECT p.category,
       COUNT(i.order_item_id) AS order_lines,
       COUNT(r.return_id) AS returned_lines,
       ROUND(100.0 * COUNT(r.return_id) / COUNT(i.order_item_id), 2) AS return_rate_pct,
       ROUND(SUM(i.line_total), 2) AS gross_sales,
       ROUND(COALESCE(SUM(r.refund_amount), 0), 2) AS refund_amount,
       ROUND(100.0 * COALESCE(SUM(r.refund_amount), 0) / SUM(i.line_total), 2) AS refund_pct_of_sales
FROM fact_order_items i
JOIN dim_product p ON p.product_id = i.product_id
LEFT JOIN fact_returns r ON r.order_item_id = i.order_item_id
GROUP BY p.category
ORDER BY return_rate_pct DESC;

-- Q3: return_rate_by_region
SELECT c.region,
       COUNT(DISTINCT o.order_id) AS orders,
       COUNT(i.order_item_id) AS order_lines,
       COUNT(r.return_id) AS returned_lines,
       ROUND(100.0 * COUNT(r.return_id) / COUNT(i.order_item_id), 2) AS return_rate_pct,
       ROUND(COALESCE(SUM(r.refund_amount), 0), 2) AS refund_amount
FROM fact_orders o
JOIN dim_customer c ON c.customer_id = o.customer_id
JOIN fact_order_items i ON i.order_id = o.order_id
LEFT JOIN fact_returns r ON r.order_item_id = i.order_item_id
GROUP BY c.region
ORDER BY return_rate_pct DESC;

-- Q4: top_return_reasons
SELECT r.return_reason,
       COUNT(*) AS return_count,
       ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM fact_returns), 2) AS share_pct,
       ROUND(SUM(r.refund_amount), 2) AS refund_amount,
       ROUND(AVG(r.refund_amount), 2) AS avg_refund,
       CASE WHEN r.refund_status = 'Full' THEN 'Full refund'
            WHEN r.refund_status = 'Partial' THEN 'Partial refund'
            WHEN r.refund_status = 'Pending' THEN 'Refund pending'
            ELSE 'Not refunded' END AS refund_bucket
FROM fact_returns r
GROUP BY r.return_reason, r.refund_status
ORDER BY return_count DESC;

-- Q5: monthly_trend_with_lag
SELECT d.year, d.month, d.month_name,
       COUNT(DISTINCT o.order_id) AS orders,
       COUNT(i.order_item_id) AS order_lines,
       COUNT(r.return_id) AS returned_lines,
       ROUND(100.0 * COUNT(r.return_id) / COUNT(i.order_item_id), 2) AS return_rate_pct,
       ROUND(COALESCE(SUM(r.refund_amount), 0), 2) AS refund_amount,
       LAG(COUNT(r.return_id)) OVER (ORDER BY d.year, d.month) AS prev_month_returns,
       COUNT(r.return_id) - LAG(COUNT(r.return_id)) OVER (ORDER BY d.year, d.month) AS returns_change_vs_prev_month
FROM dim_date d
JOIN fact_orders o ON o.order_date = d.date_key
JOIN fact_order_items i ON i.order_id = o.order_id
LEFT JOIN fact_returns r ON r.order_item_id = i.order_item_id
GROUP BY d.year, d.month, d.month_name
ORDER BY d.year, d.month;

-- Q6: top_products_by_return_rate
SELECT p.product_id, p.product_name, p.category,
       COUNT(i.order_item_id) AS order_lines,
       COUNT(r.return_id) AS returned_lines,
       ROUND(100.0 * COUNT(r.return_id) / COUNT(i.order_item_id), 2) AS return_rate_pct,
       ROUND(COALESCE(SUM(r.refund_amount), 0), 2) AS refund_amount
FROM fact_order_items i
JOIN dim_product p ON p.product_id = i.product_id
LEFT JOIN fact_returns r ON r.order_item_id = i.order_item_id
GROUP BY p.product_id, p.product_name, p.category
HAVING COUNT(i.order_item_id) >= 20
ORDER BY return_rate_pct DESC, returned_lines DESC
LIMIT 10;

-- Q7: refund_status_summary
SELECT r.refund_status,
       COUNT(*) AS return_count,
       ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM fact_returns), 2) AS share_pct,
       ROUND(SUM(r.refund_amount), 2) AS refund_amount,
       ROUND(AVG(julianday(r.return_date) - julianday(o.order_date)), 1) AS avg_days_order_to_return
FROM fact_returns r
JOIN fact_orders o ON o.order_id = r.order_id
GROUP BY r.refund_status
ORDER BY return_count DESC;

-- Q8: returns_by_reason_and_category
SELECT p.category, r.return_reason, COUNT(*) AS return_count,
       ROUND(SUM(r.refund_amount), 2) AS refund_amount
FROM fact_returns r
JOIN fact_order_items i ON i.order_item_id = r.order_item_id
JOIN dim_product p ON p.product_id = i.product_id
GROUP BY p.category, r.return_reason
ORDER BY p.category, return_count DESC;
