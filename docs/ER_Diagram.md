# ER Diagram — Product Returns and Refund Analysis (P7)

## How to draw it in draw.io

1. Go to [draw.io](https://app.diagrams.net) → **Create New Diagram** →
   Blank Diagram.
2. For each table below, insert a **Table** shape (Arrange → Insert →
   Table, or use the Entity Relation shapes): one row per column, with the
   primary key in bold and a key icon.
3. Draw connectors (crow's-foot): drag from the PK side to the FK side.
   Use a solid line with a crow's foot at the "many" end.
4. Colour dimensions (dim_*) light blue, facts (fact_*) light orange,
   so the star shape is visible at a glance: `dim_date` in the centre-top,
   dimensions around it, facts in the middle.
5. Label each relationship with its cardinality, e.g.
   `dim_product 1 — ∞ fact_order_items`.

## Tables and relationships

- **dim_product** (product_id PK) 1—∞ **fact_order_items** (product_id FK)
- **dim_customer** (customer_id PK) 1—∞ **fact_orders** (customer_id FK)
- **dim_date** (date_key PK) 1—∞ **fact_orders** (order_date FK) and
  1—∞ **fact_returns** (return_date FK)
- **fact_orders** (order_id PK) 1—∞ **fact_order_items** (order_id FK)
  and 1—∞ **fact_returns** (order_id FK)
- **fact_order_items** (order_item_id PK) 1—∞ **fact_returns**
  (order_item_id FK)

It is a star schema: three dimensions, three facts, no snowflaking.

## Mermaid diagram

```mermaid
erDiagram
    dim_product ||--o{ fact_order_items : "product_id"
    dim_customer ||--o{ fact_orders : "customer_id"
    dim_date ||--o{ fact_orders : "order_date"
    dim_date ||--o{ fact_returns : "return_date"
    fact_orders ||--o{ fact_order_items : "order_id"
    fact_orders ||--o{ fact_returns : "order_id"
    fact_order_items ||--o{ fact_returns : "order_item_id"

    dim_product {
        string product_id PK
        string product_name
        string category
        string brand
        float unit_price
    }
    dim_customer {
        string customer_id PK
        string customer_name
        string region
        string city
        date signup_date
    }
    dim_date {
        string date_key PK
        int year
        int month
        string month_name
        int quarter
    }
    fact_orders {
        string order_id PK
        string customer_id FK
        string order_date FK
        string channel
        string payment_method
    }
    fact_order_items {
        string order_item_id PK
        string order_id FK
        string product_id FK
        int quantity
        float unit_price
        float discount_pct
        float line_total
    }
    fact_returns {
        string return_id PK
        string order_item_id FK
        string order_id FK
        string return_date FK
        string return_reason
        string return_status
        string refund_status
        float refund_amount
    }
```
