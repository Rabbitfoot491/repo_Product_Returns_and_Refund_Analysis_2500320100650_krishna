"""
06_build_excel.py — build reports/Product_Returns_Refund_Analysis.xlsx
(KPI sheet, pivot-style summary sheets, raw summary, 2 charts) and
docs/Data_Dictionary.xlsx, both from the cleaned data and reports/kpis.json.
Run:  python src/06_build_excel.py   (from the project root)
This is a real .xlsx workbook. It is NOT a .pbix file.
"""
import json
from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.styles import Font
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parents[1]
CLEAN = ROOT / "data" / "clean"
REPORTS = ROOT / "reports"
kpis = json.loads((REPORTS / "kpis.json").read_text(encoding="utf-8"))

BOLD = Font(bold=True)


def sheet(wb, title, headers, rows):
    ws = wb.create_sheet(title)
    ws.append(headers)
    for c in ws[1]:
        c.font = BOLD
    for r in rows:
        ws.append(r)
    for i, h in enumerate(headers, 1):
        width = max(len(str(h)), *(len(str(r[i - 1])) for r in rows)) + 2
        ws.column_dimensions[get_column_letter(i)].width = min(width, 42)
    return ws


def main():
    wb = Workbook()
    wb.remove(wb.active)

    # KPI sheet
    ws = wb.create_sheet("KPIs")
    ws["A1"] = "Product Returns and Refund Analysis — KPIs (2025, synthetic data)"
    ws["A1"].font = Font(bold=True, size=13)
    kpi_rows = [
        ("Total orders", kpis["total_orders"]),
        ("Total order lines", kpis["total_order_lines"]),
        ("Total gross sales (Rs)", kpis["total_gross_sales"]),
        ("Total refund amount (Rs)", kpis["total_refund_amount"]),
        ("Net sales (Rs)", kpis["net_sales"]),
        ("Returned lines", kpis["returned_lines"]),
        ("Returned orders", kpis["returned_orders"]),
        ("Return rate — lines (%)", kpis["return_rate_lines_pct"]),
        ("Return rate — orders (%)", kpis["return_rate_orders_pct"]),
        ("Refund as % of sales", kpis["refund_pct_of_sales"]),
        ("Avg days order to return", kpis["avg_days_order_to_return"]),
        ("Orphan returns", kpis["orphan_returns_count"]),
    ]
    ws.append([]); ws.append(["KPI", "Value"])
    for c in ws[3]:
        c.font = BOLD
    for k, v in kpi_rows:
        ws.append([k, v])
    ws.column_dimensions["A"].width = 32
    ws.column_dimensions["B"].width = 22

    # Summary sheets from kpis.json
    cat = sheet(wb, "By_Category",
                ["category", "order_lines", "returned_lines", "return_rate_pct",
                 "gross_sales", "refund_amount"],
                [[d["category"], d["order_lines"], d["returned_lines"],
                  d["return_rate_pct"], d["gross_sales"], d["refund_amount"]]
                 for d in kpis["return_rate_by_category"]])
    reg = sheet(wb, "By_Region",
                ["region", "order_lines", "returned_lines", "return_rate_pct", "refund_amount"],
                [[d["region"], d["order_lines"], d["returned_lines"],
                  d["return_rate_pct"], d["refund_amount"]]
                 for d in kpis["return_rate_by_region"]])
    reasons = pd.read_csv(CLEAN / "returns.csv").groupby("return_reason").agg(
        return_count=("return_id", "count"), refund_amount=("refund_amount", "sum")).reset_index()
    reasons = reasons.sort_values("return_count", ascending=False)
    sheet(wb, "By_Reason", ["return_reason", "return_count", "refund_amount"],
          [[r.return_reason, int(r.return_count), round(float(r.refund_amount), 2)]
           for r in reasons.itertuples()])
    mon = sheet(wb, "Monthly",
                ["month", "order_lines", "returned_lines", "return_rate_pct",
                 "gross_sales", "refund_amount"],
                [[d["month"], d["order_lines"], d["returned_lines"],
                  d["return_rate_pct"], d["gross_sales"], d["refund_amount"]]
                 for d in kpis["monthly_trend"]])
    sheet(wb, "Top_Products",
          ["product_id", "product_name", "category", "order_lines",
           "returned_lines", "return_rate_pct", "refund_amount"],
          [[d["product_id"], d["product_name"], d["category"], d["order_lines"],
            d["returned_lines"], d["return_rate_pct"], d["refund_amount"]]
           for d in kpis["top_5_products_by_return_rate_min20_lines"]])

    # Raw summary: row counts of the cleaned tables
    counts = [(f.name, len(pd.read_csv(f))) for f in sorted(CLEAN.glob("*.csv"))]
    sheet(wb, "Raw_Summary", ["clean_file", "rows"], counts)

    # Chart 1: return rate by category (bar)
    ch1 = BarChart(); ch1.type = "col"; ch1.style = 10
    ch1.title = "Return rate by category (%)"; ch1.y_axis.title = "Return rate (%)"
    ch1.x_axis.title = "Category"
    ch1.add_data(Reference(cat, min_col=4, min_row=1, max_row=1 + len(kpis["return_rate_by_category"])), titles_from_data=True)
    ch1.set_categories(Reference(cat, min_col=1, min_row=2, max_row=1 + len(kpis["return_rate_by_category"])))
    ch1.shape = 4
    cat.add_chart(ch1, "H2")

    # Chart 2: monthly return rate (line)
    ch2 = LineChart(); ch2.style = 10
    ch2.title = "Monthly return rate (%) — 2025"; ch2.y_axis.title = "Return rate (%)"
    ch2.x_axis.title = "Month"
    ch2.add_data(Reference(mon, min_col=4, min_row=1, max_row=1 + len(kpis["monthly_trend"])), titles_from_data=True)
    ch2.set_categories(Reference(mon, min_col=1, min_row=2, max_row=1 + len(kpis["monthly_trend"])))
    mon.add_chart(ch2, "H2")

    out = REPORTS / "Product_Returns_Refund_Analysis.xlsx"
    wb.save(out)
    print(f"Wrote {out}")

    # Data dictionary workbook
    dd = Workbook(); dd.remove(dd.active)
    rows = [
        ("products", "product_id", "TEXT", "Unique product code", "P001"),
        ("products", "product_name", "TEXT", "Brand + category + model", "NovaTech Electronics Model 01"),
        ("products", "category", "TEXT", "Product category (6 values)", "Electronics"),
        ("products", "brand", "TEXT", "Brand name", "NovaTech"),
        ("products", "unit_price", "REAL", "Catalogue price, > 0", "999.00"),
        ("customers", "customer_id", "TEXT", "Unique customer code", "C0001"),
        ("customers", "customer_name", "TEXT", "Synthetic Indian name", "Aarav Sharma"),
        ("customers", "region", "TEXT", "Customer region", "North"),
        ("customers", "city", "TEXT", "City within the region", "Delhi"),
        ("customers", "signup_date", "DATE", "Signup date in 2025", "2025-03-14"),
        ("orders", "order_id", "TEXT", "Unique order code", "O00001"),
        ("orders", "customer_id", "TEXT", "FK to customers", "C0042"),
        ("orders", "order_date", "DATE", "Order date in 2025", "2025-06-21"),
        ("orders", "channel", "TEXT", "Sales channel", "Online"),
        ("orders", "payment_method", "TEXT", "Payment method", "UPI"),
        ("order_items", "order_item_id", "TEXT", "Unique order-line code", "OI00001"),
        ("order_items", "order_id", "TEXT", "FK to orders", "O00001"),
        ("order_items", "product_id", "TEXT", "FK to products", "P001"),
        ("order_items", "quantity", "INTEGER", "Units in the line, > 0", "1"),
        ("order_items", "unit_price", "REAL", "Price charged per unit", "999.00"),
        ("order_items", "discount_pct", "REAL", "Discount %, 0-100", "10"),
        ("order_items", "line_total", "REAL", "quantity x unit_price x (1 - discount/100)", "1798.20"),
        ("returns", "return_id", "TEXT", "Unique return code", "R0001"),
        ("returns", "order_item_id", "TEXT", "FK to order_items", "OI00001"),
        ("returns", "order_id", "TEXT", "FK to orders", "O00001"),
        ("returns", "return_date", "DATE", "Return date = order date + 2-20 days", "2025-06-28"),
        ("returns", "return_reason", "TEXT", "Why it was returned (7 values)", "Size/Fit issue"),
        ("returns", "return_status", "TEXT", "Return decision", "Approved"),
        ("returns", "refund_status", "TEXT", "Refund outcome", "Full"),
        ("returns", "refund_amount", "REAL", "Money actually refunded", "1798.20"),
    ]
    ws = sheet(dd, "Data_Dictionary", ["table", "column", "type", "description", "example/value"], rows)
    dd_out = ROOT / "docs" / "Data_Dictionary.xlsx"
    dd.save(dd_out)
    print(f"Wrote {dd_out}")


if __name__ == "__main__":
    main()
