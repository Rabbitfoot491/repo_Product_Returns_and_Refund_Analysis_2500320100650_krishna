"""
04_analysis.py — compute KPIs from data/clean/*.csv, save reports/kpis.json
and 4 charts in reports/charts/ (monthly trend, by category, by region,
by return reason). All numbers come from the cleaned data — none are
hard-coded. Assumptions (see also README / docs/03_Report.md):
  * Return rate (lines)   = returned order lines / total order lines.
  * Return rate (orders)  = orders with >=1 return / total orders.
  * Refund amount is the money actually refunded: Full = line_total,
    Partial = 40-80% of line_total, Pending / Not refunded = 0 in the
    source data (the refund has not been paid yet / was refused).
  * Average days to refund is proxied by average days from order date
    to return date (the data has no separate refund-paid date).
Run:  python src/04_analysis.py   (from the project root)
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CLEAN = ROOT / "data" / "clean"
REPORTS = ROOT / "reports"
CHARTS = REPORTS / "charts"
CHARTS.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({"figure.dpi": 150, "axes.titlesize": 12, "axes.labelsize": 10})


def save_chart(fig, name):
    fig.tight_layout()
    fig.savefig(CHARTS / name, bbox_inches="tight")
    plt.close(fig)
    print(f"  chart: {name}")


def main():
    products = pd.read_csv(CLEAN / "products.csv")
    customers = pd.read_csv(CLEAN / "customers.csv")
    orders = pd.read_csv(CLEAN / "orders.csv", parse_dates=["order_date"])
    items = pd.read_csv(CLEAN / "order_items.csv")
    returns = pd.read_csv(CLEAN / "returns.csv", parse_dates=["return_date"])

    merged = items.merge(products[["product_id", "product_name", "category"]], on="product_id")
    merged = merged.merge(orders[["order_id", "customer_id", "order_date"]], on="order_id")
    merged = merged.merge(customers[["customer_id", "region"]], on="customer_id")
    ret = returns.merge(items[["order_item_id", "line_total"]], on="order_item_id", suffixes=("", "_line"))
    ret = ret.merge(orders[["order_id", "order_date"]], on="order_id")
    ret["days_to_return"] = (ret["return_date"] - ret["order_date"]).dt.days

    total_orders = int(len(orders))
    total_lines = int(len(items))
    total_gross = round(float(items["line_total"].sum()), 2)
    total_refund = round(float(returns["refund_amount"].sum()), 2)
    net_sales = round(total_gross - total_refund, 2)
    returned_lines = int(len(returns))
    returned_orders = int(returns["order_id"].nunique())
    return_rate_lines = round(100 * returned_lines / total_lines, 2)
    return_rate_orders = round(100 * returned_orders / total_orders, 2)
    refund_pct_sales = round(100 * total_refund / total_gross, 2) if total_gross else 0.0
    avg_days = round(float(ret["days_to_return"].mean()), 2)

    def rate_table(df, col):
        g = df.groupby(col).agg(order_lines=("order_item_id", "count"))
        r = returns.merge(items[["order_item_id", "product_id"]], on="order_item_id")
        return g

    by_cat = merged.groupby("category").agg(order_lines=("order_item_id", "count"),
                                            gross_sales=("line_total", "sum")).reset_index()
    rc = returns.merge(items[["order_item_id", "product_id"]], on="order_item_id")
    rc = rc.merge(products[["product_id", "product_name", "category"]], on="product_id")
    cat_ret = rc.groupby("category").agg(returned_lines=("return_id", "count"),
                                         refund_amount=("refund_amount", "sum")).reset_index()
    by_cat = by_cat.merge(cat_ret, on="category", how="left").fillna(0)
    by_cat["return_rate_pct"] = (100 * by_cat["returned_lines"] / by_cat["order_lines"]).round(2)
    by_cat["gross_sales"] = by_cat["gross_sales"].round(2)
    by_cat["refund_amount"] = by_cat["refund_amount"].round(2)
    by_cat = by_cat.sort_values("return_rate_pct", ascending=False)

    by_reg = merged.groupby("region").agg(order_lines=("order_item_id", "count")).reset_index()
    rr = returns.merge(orders[["order_id", "customer_id"]], on="order_id")
    rr = rr.merge(customers[["customer_id", "region"]], on="customer_id")
    reg_ret = rr.groupby("region").agg(returned_lines=("return_id", "count"),
                                       refund_amount=("refund_amount", "sum")).reset_index()
    by_reg = by_reg.merge(reg_ret, on="region", how="left").fillna(0)
    by_reg["return_rate_pct"] = (100 * by_reg["returned_lines"] / by_reg["order_lines"]).round(2)
    by_reg["refund_amount"] = by_reg["refund_amount"].round(2)
    by_reg = by_reg.sort_values("return_rate_pct", ascending=False)

    reasons = (returns.groupby("return_reason")
               .agg(return_count=("return_id", "count"),
                    refund_amount=("refund_amount", "sum")).reset_index()
               .sort_values("return_count", ascending=False))
    reasons["share_pct"] = (100 * reasons["return_count"] / len(returns)).round(2)

    prod = merged.groupby(["product_id", "product_name", "category"]).agg(
        order_lines=("order_item_id", "count")).reset_index()
    pr = rc.groupby("product_id").agg(returned_lines=("return_id", "count"),
                                      refund_amount=("refund_amount", "sum")).reset_index()
    prod = prod.merge(pr, on="product_id", how="left").fillna(0)
    prod["return_rate_pct"] = (100 * prod["returned_lines"] / prod["order_lines"]).round(2)
    top_products = prod[prod["order_lines"] >= 20].sort_values(
        ["return_rate_pct", "returned_lines"], ascending=False).head(5)

    monthly = merged.copy()
    monthly["month"] = monthly["order_date"].dt.to_period("M").astype(str)
    m = monthly.groupby("month").agg(order_lines=("order_item_id", "count"),
                                     gross_sales=("line_total", "sum")).reset_index()
    rm = returns.merge(orders[["order_id", "order_date"]], on="order_id")
    rm["month"] = rm["order_date"].dt.to_period("M").astype(str)
    mm = rm.groupby("month").agg(returned_lines=("return_id", "count"),
                                 refund_amount=("refund_amount", "sum")).reset_index()
    monthly = m.merge(mm, on="month", how="left").fillna(0).sort_values("month")
    monthly["return_rate_pct"] = (100 * monthly["returned_lines"] / monthly["order_lines"]).round(2)

    for _df in (by_cat, by_reg, reasons, top_products, monthly):
        for _c in ("refund_amount", "gross_sales"):
            if _c in _df.columns:
                _df[_c] = _df[_c].round(2)
    orphan_count = int(pd.read_csv(REPORTS / "orphan_returns.csv").shape[0]) \
        if (REPORTS / "orphan_returns.csv").exists() else 0

    kpis = {
        "total_orders": total_orders, "total_order_lines": total_lines,
        "total_gross_sales": total_gross, "total_refund_amount": total_refund,
        "net_sales": net_sales, "returned_lines": returned_lines,
        "returned_orders": returned_orders,
        "return_rate_lines_pct": return_rate_lines,
        "return_rate_orders_pct": return_rate_orders,
        "refund_pct_of_sales": refund_pct_sales,
        "avg_days_order_to_return": avg_days,
        "orphan_returns_count": orphan_count,
        "top_5_return_reasons": reasons.head(5).to_dict("records"),
        "top_5_products_by_return_rate_min20_lines": top_products.to_dict("records"),
        "return_rate_by_category": by_cat.to_dict("records"),
        "return_rate_by_region": by_reg.to_dict("records"),
        "monthly_trend": monthly.to_dict("records"),
        "refund_by_status": returns.groupby("refund_status").agg(
            return_count=("return_id", "count"),
            refund_amount=("refund_amount", "sum")).reset_index().assign(
            refund_amount=lambda d: d["refund_amount"].round(2)).to_dict("records"),
    }
    (REPORTS / "kpis.json").write_text(json.dumps(kpis, indent=2), encoding="utf-8")
    print(json.dumps({k: kpis[k] for k in list(kpis)[:12]}, indent=2))

    # ---- Charts ----
    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.plot(monthly["month"], monthly["return_rate_pct"], marker="o")
    ax.set_title("Monthly Return Rate (%) — 2025")
    ax.set_xlabel("Month"); ax.set_ylabel("Return rate (%)")
    ax.tick_params(axis="x", rotation=45)
    ax.grid(alpha=0.3)
    save_chart(fig, "monthly_trend.png")

    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.bar(by_cat["category"], by_cat["return_rate_pct"])
    ax.set_title("Return Rate by Category (%)")
    ax.set_xlabel("Category"); ax.set_ylabel("Return rate (%)")
    plt.setp(ax.get_xticklabels(), rotation=20, ha="right")
    ax.grid(axis="y", alpha=0.3)
    save_chart(fig, "return_rate_by_category.png")

    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.bar(by_reg["region"], by_reg["return_rate_pct"])
    ax.set_title("Return Rate by Region (%)")
    ax.set_xlabel("Region"); ax.set_ylabel("Return rate (%)")
    ax.grid(axis="y", alpha=0.3)
    save_chart(fig, "return_rate_by_region.png")

    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.barh(reasons["return_reason"], reasons["return_count"])
    ax.set_title("Returns by Reason")
    ax.set_xlabel("Number of returns"); ax.set_ylabel("Return reason")
    ax.invert_yaxis(); ax.grid(axis="x", alpha=0.3)
    save_chart(fig, "returns_by_reason.png")
    print("Wrote reports/kpis.json and 4 charts")


if __name__ == "__main__":
    main()
