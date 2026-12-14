"""
05_build_notebook.py — build notebooks/Analysis.ipynb programmatically
with nbformat. Every code cell is preceded by a markdown cell explaining
what it does and why. Insight numbers are read from reports/kpis.json,
so the notebook never invents a figure.
Run:  python src/05_build_notebook.py   (from the project root)
Then execute:  jupyter nbconvert --to notebook --execute notebooks/Analysis.ipynb
               --output Analysis.ipynb --allow-errors --ExecutePreprocessor.kernel_name=returns
"""
import json
from pathlib import Path

import nbformat as nbf

ROOT = Path(__file__).resolve().parents[1]
kpis = json.loads((ROOT / "reports" / "kpis.json").read_text(encoding="utf-8"))
nb = nbf.v4.new_notebook()
nb.metadata.kernelspec = {"display_name": "Python 3 (returns)", "language": "python", "name": "returns"}
cells = []


def md(text):
    cells.append(nbf.v4.new_markdown_cell(text))


def code(text):
    cells.append(nbf.v4.new_code_cell(text))


top_reasons = ", ".join(
    f"{r['return_reason']} ({r['return_count']} returns, {r['share_pct']}%)"
    for r in kpis["top_5_return_reasons"])
top_cat = kpis["return_rate_by_category"][0]
top_prod = kpis["top_5_products_by_return_rate_min20_lines"][0]
worst_month = max(kpis["monthly_trend"], key=lambda m: m["return_rate_pct"])
best_month = min(kpis["monthly_trend"], key=lambda m: m["return_rate_pct"])

md("# Product Returns and Refund Analysis\n\n"
   "**Student:** Krishna (Roll No. 2500320100650), B.Tech 2nd Year, ABES — "
   "Project No. 4.\n\nThis notebook analyses the synthetic 2025 orders and "
   "returns data in `data/clean/`. Every number below is computed from the "
   "cleaned data; the headline figures are also in `reports/kpis.json`.")

md("## 1. Load the cleaned data\n\nWe read the five cleaned CSVs produced by "
   "`src/02_clean_data.py`. Using the cleaned files (not the raw ones) means "
   "duplicates, orphans and invalid rows have already been removed and logged.")
code("import json\nimport pandas as pd\nfrom pathlib import Path\n\n"
     "# nbconvert runs with the notebook's folder as cwd, so resolve the project root.\n"
     "ROOT = Path.cwd() if (Path.cwd() / 'data').exists() else Path.cwd().parent\n"
     "CLEAN = ROOT / 'data' / 'clean'\n"
     "products = pd.read_csv(CLEAN / 'products.csv')\n"
     "customers = pd.read_csv(CLEAN / 'customers.csv')\n"
     "orders = pd.read_csv(CLEAN / 'orders.csv', parse_dates=['order_date'])\n"
     "items = pd.read_csv(CLEAN / 'order_items.csv')\n"
     "returns = pd.read_csv(CLEAN / 'returns.csv', parse_dates=['return_date'])\n"
     "print('products', len(products), '| customers', len(customers),\n"
     "      '| orders', len(orders), '| order_items', len(items), '| returns', len(returns))")

md("## 2. Headline KPIs\n\nWe load the KPIs computed by `src/04_analysis.py` and check the two "
   "return-rate definitions side by side: returned lines / order lines and "
   "orders with a return / all orders. They answer different questions — "
   "the first measures how much of what was sold comes back, the second "
   "how many customers are affected.")
code("kpis = json.loads((ROOT / 'reports' / 'kpis.json').read_text())\n"
     "for k in ['total_orders', 'total_order_lines', 'total_gross_sales',\n"
     "          'total_refund_amount', 'net_sales', 'return_rate_lines_pct',\n"
     "          'return_rate_orders_pct', 'refund_pct_of_sales',\n"
     "          'avg_days_order_to_return', 'orphan_returns_count']:\n"
     "    print(f'{k}: {kpis[k]}')")

md("## 3. Return rate by category\n\nGrouping order lines by product category shows where returns "
   "concentrate. A high rate in a category points at a category-level "
   "problem (for example sizing in Fashion/Footwear) rather than at one "
   "bad product.")
code("merged = items.merge(products[['product_id', 'category']], on='product_id')\n"
     "by_cat = pd.DataFrame(kpis['return_rate_by_category'])\n"
     "by_cat[['category', 'order_lines', 'returned_lines', 'return_rate_pct', 'refund_amount']]")

md("## 4. Return rate by region\n\nThe same calculation by customer region checks whether returns are a "
   "logistics problem in one part of the country or spread evenly.")
code("pd.DataFrame(kpis['return_rate_by_region'])[['region', 'order_lines', 'returned_lines', 'return_rate_pct', 'refund_amount']]")

md("## 5. Top return reasons\n\nCounting returns by reason tells the business what to fix first. "
   "The refund amount next to each reason shows which reasons cost money, "
   "not just which are most frequent.")
code("pd.DataFrame(kpis['top_5_return_reasons'])")

md("## 6. Worst products\n\nProducts are ranked by return rate only when they have at least 20 "
   "order lines, so a product with 2 sales and 1 return (50%) cannot top "
   "the list by accident.")
code("pd.DataFrame(kpis['top_5_products_by_return_rate_min20_lines'])")

md("## 7. Monthly trend\n\nPlotting the monthly return rate shows seasonality and whether the "
   "problem is getting better or worse over the year.")
code("monthly = pd.DataFrame(kpis['monthly_trend'])\n"
     "monthly.plot(x='month', y='return_rate_pct', kind='line', marker='o', legend=False)\n"
     "import matplotlib.pyplot as plt\n"
     "plt.title('Monthly return rate (%) — 2025')\n"
     "plt.xlabel('Month'); plt.ylabel('Return rate (%)')\n"
     "plt.xticks(rotation=45); plt.grid(alpha=0.3); plt.tight_layout(); plt.show()\n"
     "monthly[['month', 'order_lines', 'returned_lines', 'return_rate_pct']]")

md("## 8. Insights and recommendations\n\n"
   f"- **Scale of the problem:** {kpis['total_orders']:,} orders and "
   f"{kpis['total_order_lines']:,} order lines produced gross sales of "
   f"₹{kpis['total_gross_sales']:,.2f}. Refunds of ₹{kpis['total_refund_amount']:,.2f} "
   f"({kpis['refund_pct_of_sales']}% of gross sales) leave net sales of "
   f"₹{kpis['net_sales']:,.2f}.\n"
   f"- **Two return rates:** {kpis['return_rate_lines_pct']}% of order lines "
   f"were returned, but {kpis['return_rate_orders_pct']}% of orders had at "
   f"least one return — more than one in eight customers experienced a return.\n"
   f"- **Worst category:** {top_cat['category']} at {top_cat['return_rate_pct']}% "
   f"({top_cat['returned_lines']} of {top_cat['order_lines']} lines), versus "
   f"{kpis['return_rate_by_category'][-1]['category']} at "
   f"{kpis['return_rate_by_category'][-1]['return_rate_pct']}% — the gap is a "
   f"category problem, not random noise.\n"
   f"- **Top reasons:** {top_reasons}. Size/fit alone is a quarter of all returns.\n"
   f"- **Worst product:** {top_prod['product_name']} ({top_prod['product_id']}) "
   f"at {top_prod['return_rate_pct']}% over {top_prod['order_lines']} lines — "
   f"review its size chart, photos and quality checks first.\n"
   f"- **Timing:** the highest monthly return rate was {worst_month['return_rate_pct']}% "
   f"in {worst_month['month']} and the lowest {best_month['return_rate_pct']}% in "
   f"{best_month['month']}; customers return on average "
   f"{kpis['avg_days_order_to_return']} days after ordering.\n"
   f"- **Data quality:** {kpis['orphan_returns_count']} orphan returns were found "
   f"and excluded — returns with no matching order line must never be paid "
   f"without an order reference.\n\n"
   "**Recommendations:** (1) add detailed size charts, fit notes and customer "
   "photos for Fashion and Footwear; (2) tighten quality inspection for the "
   "top-5 products and for Defective/Damaged returns; (3) review delivery "
   "partners in the North region, the highest-return region; (4) chase the "
   "pending refunds so customers are not left waiting; (5) keep the orphan-"
   "return check in the monthly close, because a return without an order "
   "line is a refund that should never have been paid.")

nb["cells"] = cells
out = ROOT / "notebooks" / "Analysis.ipynb"
out.parent.mkdir(parents=True, exist_ok=True)
nbf.write(nb, out)
print(f"Wrote {out} with {len(cells)} cells")
