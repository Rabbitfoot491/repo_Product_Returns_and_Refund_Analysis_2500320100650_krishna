"""
01_generate_data.py — Product Returns and Refund Analysis
Generates an ORIGINAL synthetic dataset (seed 42) into data/raw/.
Period: 2025-01-01 to 2025-12-31. No real customer/order data is used.
Tables: products (120), customers (1500), orders (5000),
        order_items (~7500), returns (~650, incl. 15 orphan rows).

Injected data-quality problems (raw ONLY — see docs/Data_Dictionary.md
and reports/data_quality_report.md for the exact list):
  * 30 exact duplicate rows (products 5, customers 5, order_items 10, returns 10)
  * Missing values: customers.region 15, products.unit_price 5,
    order_items.discount_pct 20, returns.refund_status 10
  * Inconsistent category text: 40 product rows with lower-case /
    upper-case / leading-trailing whitespace in `category`
  * Invalid quantities: 8 order_items rows with qty 0 or -1
  * Invalid dates: 6 orders with an impossible order_date string,
    4 returns with an impossible return_date string
  * 15 orphan returns whose order_item_id matches no order_items row
Run:  python src/01_generate_data.py   (from the project root)
"""
import csv
import random
from pathlib import Path

import numpy as np

SEED = 42
START, END = "2025-01-01", "2025-12-31"
ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)

rng = random.Random(SEED)
np_rng = np.random.default_rng(SEED)

CATEGORIES = {
    "Electronics": (999, 4999, ["NovaTech", "VoltEdge", "PixelPro"]),
    "Fashion": (499, 2999, ["UrbanVogue", "TrendLine", "ModaWear"]),
    "Home & Kitchen": (299, 3499, ["HomeNest", "KitchenPro", "CozyLiving"]),
    "Beauty & Personal Care": (199, 1999, ["GlowLab", "PureSkin", "HerbalCare"]),
    "Sports & Fitness": (399, 3999, ["FitCore", "ActivePro", "SportX"]),
    "Footwear": (599, 3999, ["StepUp", "RunLite", "UrbanSole"]),
}
# Return propensity per category (used to pick returned lines, so the
# pattern is realistic: size/fit drives Fashion & Footwear returns).
RETURN_P = {"Electronics": 0.07, "Fashion": 0.13, "Home & Kitchen": 0.06,
            "Beauty & Personal Care": 0.05, "Sports & Fitness": 0.08,
            "Footwear": 0.12}
REASONS = ["Defective/Damaged", "Wrong item delivered", "Size/Fit issue",
           "Late delivery", "Quality not as expected", "Changed mind",
           "Missing parts/accessories"]
# Reason weights per category (rows sum to 1, loosely).
REASON_W = {
    "Electronics": [0.30, 0.10, 0.02, 0.08, 0.20, 0.10, 0.20],
    "Fashion": [0.08, 0.10, 0.45, 0.08, 0.15, 0.12, 0.02],
    "Home & Kitchen": [0.18, 0.12, 0.02, 0.10, 0.22, 0.16, 0.20],
    "Beauty & Personal Care": [0.10, 0.08, 0.02, 0.08, 0.35, 0.25, 0.12],
    "Sports & Fitness": [0.15, 0.10, 0.20, 0.10, 0.20, 0.20, 0.05],
    "Footwear": [0.10, 0.08, 0.50, 0.08, 0.12, 0.10, 0.02],
}
REGIONS = ["North", "South", "East", "West", "Central"]
CITIES = {"North": ["Delhi", "Lucknow", "Jaipur"], "South": ["Bengaluru", "Chennai", "Hyderabad"],
          "East": ["Kolkata", "Patna", "Bhubaneswar"], "West": ["Mumbai", "Pune", "Ahmedabad"],
          "Central": ["Bhopal", "Indore", "Nagpur"]}
FIRST = ["Aarav", "Vivaan", "Aditya", "Arjun", "Sai", "Reyansh", "Krishna", "Ishaan",
         "Rohan", "Kabir", "Ananya", "Diya", "Aadhya", "Myra", "Sara", "Ira",
         "Priya", "Sneha", "Riya", "Kavya", "Neha", "Pooja", "Amit", "Vikram",
         "Rahul", "Suresh", "Meera", "Anita", "Karan", "Nikhil"]
LAST = ["Sharma", "Verma", "Patel", "Gupta", "Mehta", "Iyer", "Reddy", "Khan",
        "Singh", "Das", "Nair", "Joshi", "Agarwal", "Mishra", "Chopra", "Rao"]


def rand_date():
    start = np.datetime64(START); end = np.datetime64(END)
    d = start + np_rng.integers(0, (end - start).astype(int) + 1)
    return str(d)


def write_csv(name, fieldnames, rows):
    with open(RAW / name, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader(); w.writerows(rows)
    print(f"{name}: {len(rows)} rows")


def main():
    # ---- products: 120, 20 per category ----
    products, pid = [], 1
    for cat, (lo, hi, brands) in CATEGORIES.items():
        for i in range(20):
            price = round(rng.uniform(lo, hi), 2)
            products.append({"product_id": f"P{pid:03d}",
                             "product_name": f"{rng.choice(brands)} {cat.split()[0]} Model {i+1:02d}",
                             "category": cat, "brand": rng.choice(brands),
                             "unit_price": price})
            pid += 1

    # ---- customers: 1500 ----
    customers = []
    for i in range(1, 1501):
        region = rng.choice(REGIONS)
        customers.append({"customer_id": f"C{i:04d}",
                          "customer_name": f"{rng.choice(FIRST)} {rng.choice(LAST)}",
                          "region": region, "city": rng.choice(CITIES[region]),
                          "signup_date": rand_date()})

    # ---- orders: 5000 ----
    orders = []
    for i in range(1, 5001):
        orders.append({"order_id": f"O{i:05d}",
                       "customer_id": f"C{rng.randint(1, 1500):04d}",
                       "order_date": rand_date(),
                       "channel": rng.choices(["Online", "Mobile App", "Store"], [0.55, 0.30, 0.15])[0],
                       "payment_method": rng.choices(["UPI", "Card", "Net Banking", "COD"], [0.40, 0.30, 0.15, 0.15])[0]})

    # ---- order_items: 1 line 60%, 2 lines 30%, 3 lines 10% ----
    items, iid = [], 1
    order_date = {o["order_id"]: o["order_date"] for o in orders}
    for o in orders:
        n = rng.choices([1, 2, 3], [0.60, 0.30, 0.10])[0]
        for p in rng.sample(products, n):
            qty = rng.choices([1, 2, 3], [0.80, 0.15, 0.05])[0]
            unit_price = round(p["unit_price"] * rng.uniform(0.95, 1.05), 2)
            discount = rng.choices([0, 5, 10, 15, 20], [0.45, 0.20, 0.15, 0.10, 0.10])[0]
            line_total = round(qty * unit_price * (1 - discount / 100), 2)
            items.append({"order_item_id": f"OI{iid:05d}", "order_id": o["order_id"],
                          "product_id": p["product_id"], "quantity": qty,
                          "unit_price": unit_price, "discount_pct": discount,
                          "line_total": line_total})
            iid += 1

    # ---- returns: weighted by category propensity ----
    prod_cat = {p["product_id"]: p["category"] for p in products}
    candidates = [it for it in items if rng.random() < RETURN_P[prod_cat[it["product_id"]]] * 1.9]
    # target ~650 returns; scale the candidate pool deterministically
    rng.shuffle(candidates)
    chosen = candidates[:650]
    returns, rid = [], 1
    for it in chosen:
        cat = prod_cat[it["product_id"]]
        reason = rng.choices(REASONS, REASON_W[cat])[0]
        status = rng.choices(["Approved", "Rejected", "Pending"], [0.82, 0.08, 0.10])[0]
        if status == "Rejected":
            refund_status, refund_amt = "Not refunded", 0.0
        else:
            refund_status = rng.choices(["Full", "Partial", "Pending"], [0.70, 0.20, 0.10])[0]
            refund_amt = (it["line_total"] if refund_status == "Full"
                          else round(it["line_total"] * rng.uniform(0.4, 0.8), 2)
                          if refund_status == "Partial" else 0.0)
        import datetime
        od = datetime.date.fromisoformat(order_date[it["order_id"]])
        rd = od + datetime.timedelta(days=rng.randint(2, 20))
        if rd > datetime.date(2025, 12, 31):
            rd = datetime.date(2025, 12, 31)
        returns.append({"return_id": f"R{rid:04d}", "order_item_id": it["order_item_id"],
                        "order_id": it["order_id"], "return_date": rd.isoformat(),
                        "return_reason": reason, "return_status": status,
                        "refund_status": refund_status, "refund_amount": refund_amt})
        rid += 1

    # ---- INJECT data-quality problems (raw only) ----
    injected = {}
    # 1. exact duplicates are injected LAST (after every other mutation),
    #    so they stay exact duplicates: 5 + 5 + 10 + 10 = 30
    injected["duplicate_rows_total"] = 30
    # 2. missing values
    for r in rng.sample(customers, 15): r["region"] = ""
    for r in rng.sample(products, 5): r["unit_price"] = ""
    for r in rng.sample(items, 20): r["discount_pct"] = ""
    for r in rng.sample(returns, 10): r["refund_status"] = ""
    injected["missing_values"] = {"customers.region": 15, "products.unit_price": 5,
                                  "order_items.discount_pct": 20, "returns.refund_status": 10}
    # 3. inconsistent category casing / whitespace: 40 product rows
    for r in rng.sample(products, 40):
        r["category"] = rng.choice([r["category"].lower(), r["category"].upper(),
                                    "  " + r["category"] + " "])
    injected["inconsistent_category_rows"] = 40
    # 4. invalid quantities: 8 order_items rows (qty 0 or -1)
    for r in rng.sample(items, 8):
        r["quantity"] = rng.choice([0, -1])
    injected["invalid_quantity_rows"] = 8
    # 5. invalid dates: 6 orders, 4 returns
    for r in rng.sample(orders, 6): r["order_date"] = rng.choice(["2025-13-45", "31/02/2025", "not-a-date"])
    for r in rng.sample(returns, 4): r["return_date"] = rng.choice(["2025-02-30", "invalid"])
    injected["invalid_date_rows"] = {"orders.order_date": 6, "returns.return_date": 4}
    # 6. orphan returns: 15 with no matching order_item_id
    for k in range(15):
        returns.append({"return_id": f"RX{k+1:03d}", "order_item_id": f"OI9{k+1:04d}",
                        "order_id": "O99999", "return_date": "2025-06-15",
                        "return_reason": "Defective/Damaged", "return_status": "Approved",
                        "refund_status": "Full", "refund_amount": 999.99})
    injected["orphan_returns"] = 15

    products += [dict(rng.choice(products)) for _ in range(5)]
    customers += [dict(rng.choice(customers)) for _ in range(5)]
    items += [dict(rng.choice(items)) for _ in range(10)]
    returns += [dict(rng.choice(returns)) for _ in range(10)]
    rng.shuffle(products); rng.shuffle(customers); rng.shuffle(orders)
    rng.shuffle(items); rng.shuffle(returns)

    write_csv("products.csv", ["product_id", "product_name", "category", "brand", "unit_price"], products)
    write_csv("customers.csv", ["customer_id", "customer_name", "region", "city", "signup_date"], customers)
    write_csv("orders.csv", ["order_id", "customer_id", "order_date", "channel", "payment_method"], orders)
    write_csv("order_items.csv", ["order_item_id", "order_id", "product_id", "quantity",
                                  "unit_price", "discount_pct", "line_total"], items)
    write_csv("returns.csv", ["return_id", "order_item_id", "order_id", "return_date",
                              "return_reason", "return_status", "refund_status", "refund_amount"], returns)
    import json
    (RAW / "_injected_issues.json").write_text(json.dumps(injected, indent=2), encoding="utf-8")
    print("Injected issues:", injected)
    print("Done. Raw files in", RAW)


if __name__ == "__main__":
    main()
