"""
test_pipeline.py (P15) — pipeline checks. Prints PASS/FAIL per test and
saves reports/test_results.csv (columns: test, result, detail).
Run:  python tests/test_pipeline.py   (from the project root)
Checks: no duplicate keys, no missing required fields, valid ranges,
Python total == SQL total, every fact row has a matching dimension row.
"""
import csv
import json
import sqlite3
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CLEAN = ROOT / "data" / "clean"
REPORTS = ROOT / "reports"
REPORTS.mkdir(parents=True, exist_ok=True)

results = []


def check(name, ok, detail=""):
    results.append({"test": name, "result": "PASS" if ok else "FAIL", "detail": str(detail)})
    print(f"{'PASS' if ok else 'FAIL'}  {name}  {detail}")


def main():
    products = pd.read_csv(CLEAN / "products.csv")
    customers = pd.read_csv(CLEAN / "customers.csv")
    orders = pd.read_csv(CLEAN / "orders.csv")
    items = pd.read_csv(CLEAN / "order_items.csv")
    returns = pd.read_csv(CLEAN / "returns.csv")
    kpis = json.loads((REPORTS / "kpis.json").read_text())

    # T1 — no duplicate keys
    for name, df, key in [("products", products, "product_id"),
                          ("customers", customers, "customer_id"),
                          ("orders", orders, "order_id"),
                          ("order_items", items, "order_item_id"),
                          ("returns", returns, "return_id")]:
        check(f"T1_no_duplicate_keys_{name}", not df[key].duplicated().any(),
              f"{len(df)} rows, {int(df[key].duplicated().sum())} duplicates")

    # T2 — no missing required fields
    required = {"products": ["product_id", "product_name", "category", "unit_price"],
                "customers": ["customer_id", "customer_name", "region"],
                "orders": ["order_id", "customer_id", "order_date"],
                "order_items": ["order_item_id", "order_id", "product_id", "quantity", "line_total"],
                "returns": ["return_id", "order_item_id", "order_id", "return_date",
                            "return_reason", "refund_status", "refund_amount"]}
    frames = {"products": products, "customers": customers, "orders": orders,
              "order_items": items, "returns": returns}
    for name, cols in required.items():
        df = frames[name]
        missing = int(df[cols].isna().sum().sum()) + int((df[cols].astype(str) == "").sum().sum())
        check(f"T2_no_missing_required_{name}", missing == 0, f"{missing} missing values")

    # T3 — valid ranges
    check("T3_quantity_positive", bool((items["quantity"] > 0).all()),
          f"min quantity {items['quantity'].min()}")
    check("T3_discount_range", bool(((items["discount_pct"] >= 0) & (items["discount_pct"] <= 100)).all()),
          f"range {items['discount_pct'].min()}–{items['discount_pct'].max()}")
    check("T3_refund_non_negative", bool((returns["refund_amount"] >= 0).all()),
          f"min refund {returns['refund_amount'].min()}")
    check("T3_prices_positive", bool((products["unit_price"] > 0).all())
          and bool((items["unit_price"] > 0).all()), "all unit prices > 0")
    _m = returns.merge(orders[["order_id", "order_date"]], on="order_id")
    _days = (pd.to_datetime(_m["return_date"]) - pd.to_datetime(_m["order_date"])).dt.days
    check("T3_return_after_order", bool((_days >= 0).all()),
          f"min days order to return {_days.min()}, max {_days.max()}")

    # T4 — every fact row has a matching dimension row
    check("T4_items_have_product", bool(items["product_id"].isin(products["product_id"]).all()),
          f"{int((~items['product_id'].isin(products['product_id'])).sum())} unmatched")
    check("T4_items_have_order", bool(items["order_id"].isin(orders["order_id"]).all()),
          f"{int((~items['order_id'].isin(orders['order_id'])).sum())} unmatched")
    check("T4_orders_have_customer", bool(orders["customer_id"].isin(customers["customer_id"]).all()),
          f"{int((~orders['customer_id'].isin(customers['customer_id'])).sum())} unmatched")
    check("T4_returns_have_order_item", bool(returns["order_item_id"].isin(items["order_item_id"]).all()),
          f"{int((~returns['order_item_id'].isin(items['order_item_id'])).sum())} unmatched")
    check("T4_returns_have_order", bool(returns["order_id"].isin(orders["order_id"]).all()),
          f"{int((~returns['order_id'].isin(orders['order_id'])).sum())} unmatched")

    # T5 — Python total == SQL total (gross sales, refunds, counts)
    con = sqlite3.connect(ROOT / "data" / "returns.db")
    sql_gross, sql_refund, sql_lines, sql_returns = con.execute(
        "SELECT (SELECT ROUND(SUM(line_total),2) FROM fact_order_items),"
        " (SELECT ROUND(SUM(refund_amount),2) FROM fact_returns),"
        " (SELECT COUNT(*) FROM fact_order_items),"
        " (SELECT COUNT(*) FROM fact_returns)").fetchone()
    con.close()
    check("T5_python_sql_gross_sales_equal",
          abs(sql_gross - kpis["total_gross_sales"]) < 0.01,
          f"SQL {sql_gross} vs Python {kpis['total_gross_sales']}")
    check("T5_python_sql_refund_equal",
          abs(sql_refund - kpis["total_refund_amount"]) < 0.01,
          f"SQL {sql_refund} vs Python {kpis['total_refund_amount']}")
    check("T5_python_sql_counts_equal",
          sql_lines == kpis["total_order_lines"] and sql_returns == kpis["returned_lines"],
          f"SQL lines {sql_lines} / returns {sql_returns} vs Python "
          f"{kpis['total_order_lines']} / {kpis['returned_lines']}")

    # T6 — return rate recomputed by hand for 5 products matches kpis.json
    hand = {}
    for pid in ["P026", "P105", "P113", "P109", "P116"]:
        lines = items[items["product_id"] == pid]
        ret = returns[returns["order_item_id"].isin(lines["order_item_id"])]
        hand[pid] = round(100 * len(ret) / len(lines), 2) if len(lines) else 0
    kpi_top = {d["product_id"]: d["return_rate_pct"]
               for d in kpis["top_5_products_by_return_rate_min20_lines"]}
    ok = all(hand[pid] == kpi_top[pid] for pid in hand)
    check("T6_hand_check_5_products_return_rate", ok, str(hand))

    # T7 — orphan returns are reported (log + file agree with kpis.json)
    log = pd.read_csv(REPORTS / "data_quality_log.csv")
    logged_orphans = int(log.loc[log["issue"] == "orphan_returns", "rows_affected"].iloc[0])
    orphan_file_rows = len(pd.read_csv(REPORTS / "orphan_returns.csv"))
    check("T7_orphan_returns_reported",
          logged_orphans == orphan_file_rows == kpis["orphan_returns_count"],
          f"log {logged_orphans}, file {orphan_file_rows}, kpis {kpis['orphan_returns_count']}")

    with open(REPORTS / "test_results.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["test", "result", "detail"])
        w.writeheader(); w.writerows(results)
    n_pass = sum(1 for r in results if r["result"] == "PASS")
    print(f"\n{n_pass}/{len(results)} tests passed — see reports/test_results.csv")
    sys.exit(0 if n_pass == len(results) else 1)


if __name__ == "__main__":
    main()
