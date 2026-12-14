"""
02_clean_data.py — clean data/raw/*.csv into data/clean/*.csv.
Every rule counts the rows it affects and writes
reports/data_quality_log.csv (columns: issue, rule_applied, rows_affected).
No row is silently dropped: the only drops are exact duplicates and
orphan returns / invalid-date rows, each logged on its own line.
Run:  python src/02_clean_data.py   (from the project root)
"""
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW, CLEAN = ROOT / "data" / "raw", ROOT / "data" / "clean"
REPORTS = ROOT / "reports"
CLEAN.mkdir(parents=True, exist_ok=True)
REPORTS.mkdir(parents=True, exist_ok=True)

log = []  # (issue, rule_applied, rows_affected)


def add(issue, rule, n):
    log.append({"issue": issue, "rule_applied": rule, "rows_affected": int(n)})
    print(f"  {issue}: {n}  [{rule}]")


def clean_text(s):
    return s.astype(str).str.strip()


def main():
    products = pd.read_csv(RAW / "products.csv", dtype=str, keep_default_na=False)
    customers = pd.read_csv(RAW / "customers.csv", dtype=str, keep_default_na=False)
    orders = pd.read_csv(RAW / "orders.csv", dtype=str, keep_default_na=False)
    items = pd.read_csv(RAW / "order_items.csv", dtype=str, keep_default_na=False)
    returns = pd.read_csv(RAW / "returns.csv", dtype=str, keep_default_na=False)

    # --- 1. Exact duplicates (all columns equal), keep first ---
    for name, df in [("products", products), ("customers", customers),
                     ("orders", orders), ("order_items", items), ("returns", returns)]:
        n = int(df.duplicated().sum())
        add(f"duplicate_rows_{name}", "Drop exact duplicate rows, keep first occurrence", n)
        if name == "products": products = df.drop_duplicates().reset_index(drop=True)
        elif name == "customers": customers = df.drop_duplicates().reset_index(drop=True)
        elif name == "orders": orders = df.drop_duplicates().reset_index(drop=True)
        elif name == "order_items": items = df.drop_duplicates().reset_index(drop=True)
        else: returns = df.drop_duplicates().reset_index(drop=True)

    # --- 2. Inconsistent text: strip whitespace, standardise case ---
    for df, col, fmt in [(products, "category", "title"), (customers, "region", "title"),
                         (customers, "city", "title"), (returns, "return_reason", "strip"),
                         (returns, "return_status", "title")]:
        before = df[col].astype(str).tolist()
        df[col] = df[col].astype(str).str.strip()
        if fmt == "title":
            df[col] = df[col].str.title()
        # Home & Kitchen title-casing gives "Home & Kitchen" (correct);
        # "Beauty & Personal Care" likewise. Fix the "&" artefact if any.
        n = sum(1 for a, b in zip(before, df[col]) if a != b)
        add(f"inconsistent_text_{col}", "Strip whitespace and standardise case (title case)", n)
    # refund_status has a canonical value "Not refunded" (not "Not Refunded"):
    _rs_map = {"full": "Full", "partial": "Partial", "pending": "Pending",
               "not refunded": "Not refunded"}
    _before = returns["refund_status"].astype(str).tolist()
    returns["refund_status"] = (returns["refund_status"].astype(str).str.strip()
                                .str.lower().map(_rs_map)
                                .fillna(returns["refund_status"].astype(str).str.strip()))
    add("inconsistent_text_refund_status", "Map refund_status to canonical values (Full/Partial/Pending/Not refunded)",
        sum(1 for a, b in zip(_before, returns["refund_status"]) if a != b))
    # Title case turns "Home & Kitchen" correctly; ensure exact canonical names.
    cat_map = {c.lower(): c for c in ["Electronics", "Fashion", "Home & Kitchen",
                                      "Beauty & Personal Care", "Sports & Fitness", "Footwear"]}
    products["category"] = products["category"].str.lower().map(cat_map).fillna(products["category"])

    # --- 3. Missing values ---
    n = int((customers["region"] == "").sum())
    customers.loc[customers["region"] == "", "region"] = "Unknown"
    add("missing_customers_region", "Fill missing region with 'Unknown'", n)

    products["unit_price"] = pd.to_numeric(products["unit_price"], errors="coerce")
    n = int(products["unit_price"].isna().sum())
    med = products.groupby("category")["unit_price"].transform("median")
    products.loc[products["unit_price"].isna(), "unit_price"] = med[products["unit_price"].isna()]
    add("missing_products_unit_price", "Fill missing unit_price with category median", n)

    items["discount_pct"] = pd.to_numeric(items["discount_pct"], errors="coerce")
    n = int(items["discount_pct"].isna().sum())
    items.loc[items["discount_pct"].isna(), "discount_pct"] = 0
    add("missing_order_items_discount_pct", "Fill missing discount_pct with 0", n)

    n = int((returns["refund_status"] == "").sum())
    returns.loc[returns["refund_status"] == "", "refund_status"] = "Pending"
    add("missing_returns_refund_status", "Fill missing refund_status with 'Pending'", n)

    # --- 4. Invalid quantities (qty <= 0): set to 1, recompute line_total ---
    items["quantity"] = pd.to_numeric(items["quantity"], errors="coerce")
    items["unit_price"] = pd.to_numeric(items["unit_price"], errors="coerce")
    n = int(((items["quantity"] <= 0) | items["quantity"].isna()).sum())
    items.loc[(items["quantity"] <= 0) | items["quantity"].isna(), "quantity"] = 1
    add("invalid_quantity_order_items", "Set quantity <= 0 / missing to 1 and recompute line_total", n)
    items["line_total"] = (items["quantity"] * items["unit_price"]
                           * (1 - items["discount_pct"] / 100)).round(2)

    # --- 5. Invalid dates: parse, drop rows that cannot be parsed (logged) ---
    orders["order_date"] = pd.to_datetime(orders["order_date"], errors="coerce")
    n = int(orders["order_date"].isna().sum())
    bad_order_ids = set(orders.loc[orders["order_date"].isna(), "order_id"])
    orders = orders.dropna(subset=["order_date"]).reset_index(drop=True)
    add("invalid_date_orders", "Drop orders with unparseable order_date", n)
    # Items belonging to dropped orders cannot be trusted either.
    n_items = int(items["order_id"].isin(bad_order_ids).sum())
    items = items[~items["order_id"].isin(bad_order_ids)].reset_index(drop=True)
    add("order_items_of_invalid_date_orders", "Drop order_items of dropped invalid-date orders", n_items)

    returns["return_date"] = pd.to_datetime(returns["return_date"], errors="coerce")
    n = int(returns["return_date"].isna().sum())
    returns = returns.dropna(subset=["return_date"]).reset_index(drop=True)
    add("invalid_date_returns", "Drop returns with unparseable return_date", n)

    # --- 6. Orphan returns: no matching order_item_id ---
    valid_items = set(items["order_item_id"])
    n = int((~returns["order_item_id"].isin(valid_items)).sum())
    orphans = returns[~returns["order_item_id"].isin(valid_items)].copy()
    orphans.to_csv(REPORTS / "orphan_returns.csv", index=False)
    returns = returns[returns["order_item_id"].isin(valid_items)].reset_index(drop=True)
    add("orphan_returns", "Drop returns with no matching order_item_id (listed in reports/orphan_returns.csv)", n)

    # --- 7. Numeric types / final tidy ---
    returns["refund_amount"] = pd.to_numeric(returns["refund_amount"], errors="coerce").fillna(0).round(2)
    customers["signup_date"] = pd.to_datetime(customers["signup_date"], errors="coerce")
    orders["order_date"] = pd.to_datetime(orders["order_date"]).dt.date
    returns["return_date"] = pd.to_datetime(returns["return_date"]).dt.date
    customers["signup_date"] = pd.to_datetime(customers["signup_date"]).dt.date
    for df, cols in [(products, ["unit_price"]), (items, ["unit_price", "discount_pct", "line_total"])]:
        for c in cols:
            df[c] = pd.to_numeric(df[c], errors="coerce").round(2)

    products.to_csv(CLEAN / "products.csv", index=False)
    customers.to_csv(CLEAN / "customers.csv", index=False)
    orders.to_csv(CLEAN / "orders.csv", index=False)
    items.to_csv(CLEAN / "order_items.csv", index=False)
    returns.to_csv(CLEAN / "returns.csv", index=False)
    pd.DataFrame(log).to_csv(REPORTS / "data_quality_log.csv", index=False)
    print("\nClean row counts:")
    for name, df in [("products", products), ("customers", customers), ("orders", orders),
                     ("order_items", items), ("returns", returns)]:
        print(f"  {name}: {len(df)}")
    print("Wrote reports/data_quality_log.csv and reports/orphan_returns.csv")


if __name__ == "__main__":
    main()
