# Oracle differences (SQLite schema → Oracle)

The schema in `schema.sql` is written for SQLite. To run it on Oracle
(the ABES course database), change the following — nothing else in the
analysis logic changes:

| SQLite | Oracle |
|---|---|
| `TEXT` | `VARCHAR2(50)` for IDs / codes, `VARCHAR2(200)` for names, `VARCHAR2(20)` for dates stored as text — better: use `DATE` |
| `REAL` | `NUMBER(12,2)` for money (`unit_price`, `line_total`, `refund_amount`), `NUMBER(5,2)` for `discount_pct` |
| `INTEGER` | `NUMBER(10)` / `NUMBER(2)` |
| Date stored as `TEXT 'YYYY-MM-DD'` in `dim_date.date_key` and fact date columns | `DATE` type; load with `TO_DATE(order_date, 'YYYY-MM-DD')`; `dim_date` key becomes a `DATE` |
| `PRAGMA foreign_keys = ON;` | Not needed — Oracle enforces foreign keys by default |
| `DROP TABLE IF EXISTS ...` | Oracle has no `IF EXISTS` in DDL: use `BEGIN EXECUTE IMMEDIATE 'DROP TABLE x'; EXCEPTION WHEN OTHERS THEN NULL; END;` or drop manually |
| `CHECK (year = 2025)` | Same syntax works in Oracle |
| `AUTOINCREMENT` (not used here — IDs are natural keys) | If surrogate keys are added, use a `SEQUENCE` + trigger, or Oracle 12c+ identity column `GENERATED ALWAYS AS IDENTITY` |
| SQLite `strftime` in queries | Oracle `TO_CHAR(date, 'YYYY-MM')`, `EXTRACT(MONTH FROM date)`, `TRUNC(date,'MM')` |
| `LAG(...) OVER (PARTITION BY ... ORDER BY ...)` | Same window-function syntax works in Oracle |
| Loading CSVs | Use SQL*Loader (`sqlldr`) or Oracle SQL Developer "Import Data", instead of the Python `sqlite3` loader in `src/03_load_db.py` |

Views (recommended in Oracle, optional in SQLite): create `v_return_rate_by_product`
and `v_monthly_returns` from queries Q2 and Q5 in `queries.sql` so Power BI
can read them as ready-made tables.
