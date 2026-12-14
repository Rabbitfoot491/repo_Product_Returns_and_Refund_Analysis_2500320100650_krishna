"""
03_load_db.py — build the SQLite star-schema database from data/clean/*.csv,
run every query in sql/queries.sql and save each result to
reports/sql_outputs/qn_<name>.csv.
Run:  python src/03_load_db.py   (from the project root)
Database file: data/returns.db
"""
import csv
import re
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLEAN = ROOT / "data" / "clean"
DB = ROOT / "data" / "returns.db"
OUT = ROOT / "reports" / "sql_outputs"
OUT.mkdir(parents=True, exist_ok=True)


def load_csv(cur, table, path, columns):
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    cur.executemany(
        f"INSERT OR REPLACE INTO {table} ({','.join(columns)}) "
        f"VALUES ({','.join('?' * len(columns))})",
        [[r[c] for c in columns] for r in rows])
    print(f"  {table}: {len(rows)} rows loaded")
    return len(rows)


def main():
    if DB.exists():
        DB.unlink()
    con = sqlite3.connect(DB)
    con.execute("PRAGMA foreign_keys = ON")
    con.executescript((ROOT / "sql" / "schema.sql").read_text(encoding="utf-8"))

    load_csv(con, "dim_product", CLEAN / "products.csv",
             ["product_id", "product_name", "category", "brand", "unit_price"])
    load_csv(con, "dim_customer", CLEAN / "customers.csv",
             ["customer_id", "customer_name", "region", "city", "signup_date"])
    # dim_date: built from every order/return date in 2025
    import pandas as pd
    dates = set(pd.read_csv(CLEAN / "orders.csv", usecols=["order_date"])["order_date"])
    dates |= set(pd.read_csv(CLEAN / "returns.csv", usecols=["return_date"])["return_date"])
    months = ["January", "February", "March", "April", "May", "June", "July",
              "August", "September", "October", "November", "December"]
    dim_rows = []
    for d in sorted(dates):
        y, m, _ = (int(x) for x in d.split("-"))
        dim_rows.append((d, y, m, months[m - 1], (m - 1) // 3 + 1))
    con.executemany("INSERT OR REPLACE INTO dim_date VALUES (?,?,?,?,?)", dim_rows)
    print(f"  dim_date: {len(dim_rows)} rows loaded")

    load_csv(con, "fact_orders", CLEAN / "orders.csv",
             ["order_id", "customer_id", "order_date", "channel", "payment_method"])
    load_csv(con, "fact_order_items", CLEAN / "order_items.csv",
             ["order_item_id", "order_id", "product_id", "quantity",
              "unit_price", "discount_pct", "line_total"])
    load_csv(con, "fact_returns", CLEAN / "returns.csv",
             ["return_id", "order_item_id", "order_id", "return_date",
              "return_reason", "return_status", "refund_status", "refund_amount"])
    con.commit()

    # Split queries.sql on "-- Qn:" markers and run each one.
    text = (ROOT / "sql" / "queries.sql").read_text(encoding="utf-8")
    parts = re.split(r"-- Q\d+:\s*\S+", text)
    names = re.findall(r"-- Q\d+:\s*(\S+)", text)
    assert len(parts) - 1 == len(names), "queries.sql markers do not match query blocks"
    for name, sql in zip(names, parts[1:]):
        sql = sql.strip().rstrip(";")
        cur = con.execute(sql)
        cols = [d[0] for d in cur.description]
        rows = cur.fetchall()
        out = OUT / f"q_{name}.csv"
        with open(out, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f); w.writerow(cols); w.writerows(rows)
        print(f"  query {name}: {len(rows)} rows -> {out.name}")
    con.close()
    print("Database written to", DB)


if __name__ == "__main__":
    main()
