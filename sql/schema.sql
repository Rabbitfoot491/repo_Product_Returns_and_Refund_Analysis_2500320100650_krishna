-- schema.sql — star schema for Product Returns and Refund Analysis (SQLite)
-- Dimensions: dim_product, dim_customer, dim_date
-- Facts: fact_orders, fact_order_items, fact_returns
-- Run with:  sqlite3 returns.db < sql/schema.sql   (or via src/03_load_db.py)

PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS fact_returns;
DROP TABLE IF EXISTS fact_order_items;
DROP TABLE IF EXISTS fact_orders;
DROP TABLE IF EXISTS dim_date;
DROP TABLE IF EXISTS dim_customer;
DROP TABLE IF EXISTS dim_product;

CREATE TABLE dim_product (
    product_id   TEXT PRIMARY KEY,
    product_name TEXT NOT NULL,
    category     TEXT NOT NULL CHECK (category IN ('Electronics','Fashion','Home & Kitchen',
                        'Beauty & Personal Care','Sports & Fitness','Footwear')),
    brand        TEXT NOT NULL,
    unit_price   REAL NOT NULL CHECK (unit_price > 0)
);

CREATE TABLE dim_customer (
    customer_id   TEXT PRIMARY KEY,
    customer_name TEXT NOT NULL,
    region        TEXT NOT NULL,
    city          TEXT NOT NULL,
    signup_date   TEXT
);

CREATE TABLE dim_date (
    date_key  TEXT PRIMARY KEY,              -- 'YYYY-MM-DD'
    year      INTEGER NOT NULL CHECK (year = 2025),
    month     INTEGER NOT NULL CHECK (month BETWEEN 1 AND 12),
    month_name TEXT NOT NULL,
    quarter   INTEGER NOT NULL CHECK (quarter BETWEEN 1 AND 4)
);

CREATE TABLE fact_orders (
    order_id       TEXT PRIMARY KEY,
    customer_id    TEXT NOT NULL REFERENCES dim_customer(customer_id),
    order_date     TEXT NOT NULL REFERENCES dim_date(date_key),
    channel        TEXT NOT NULL,
    payment_method TEXT NOT NULL
);

CREATE TABLE fact_order_items (
    order_item_id TEXT PRIMARY KEY,
    order_id      TEXT NOT NULL REFERENCES fact_orders(order_id),
    product_id    TEXT NOT NULL REFERENCES dim_product(product_id),
    quantity      INTEGER NOT NULL CHECK (quantity > 0),
    unit_price    REAL NOT NULL CHECK (unit_price > 0),
    discount_pct  REAL NOT NULL CHECK (discount_pct BETWEEN 0 AND 100),
    line_total    REAL NOT NULL CHECK (line_total >= 0)
);

CREATE TABLE fact_returns (
    return_id      TEXT PRIMARY KEY,
    order_item_id  TEXT NOT NULL REFERENCES fact_order_items(order_item_id),
    order_id       TEXT NOT NULL REFERENCES fact_orders(order_id),
    return_date    TEXT NOT NULL REFERENCES dim_date(date_key),
    return_reason  TEXT NOT NULL,
    return_status  TEXT NOT NULL CHECK (return_status IN ('Approved','Rejected','Pending')),
    refund_status  TEXT NOT NULL CHECK (refund_status IN ('Full','Partial','Pending','Not refunded')),
    refund_amount  REAL NOT NULL CHECK (refund_amount >= 0)
);

CREATE INDEX idx_items_order   ON fact_order_items(order_id);
CREATE INDEX idx_items_product ON fact_order_items(product_id);
CREATE INDEX idx_returns_item  ON fact_returns(order_item_id);
CREATE INDEX idx_returns_reason ON fact_returns(return_reason);
CREATE INDEX idx_orders_customer ON fact_orders(customer_id);
