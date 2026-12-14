# Streamlit dashboard — debug report

Date: 2026-12-14 · App: `app/streamlit_app.py` · Streamlit 1.68.0

## How it was tested
- `python -m py_compile app/streamlit_app.py` — OK
- `streamlit run app/streamlit_app.py --server.port 8501` — HTTP 200, no errors in the server log
- Screenshot taken in headless Firefox (Playwright) at 1440×1000 and 1440×3200:
  `reports/screenshots/streamlit_dashboard.png` and `reports/screenshots/streamlit_dashboard_full.png`

## Result: no blocking bug found
- All 4 KPI cards render and match `reports/kpis.json` exactly:
  gross sales ₹17,458,217.94 · refund ₹1,094,361.32 · return rate 8.57% · 646 returns
- All 3 charts render: return rate by category, monthly return rate, returns by reason
- Filtered-returns table renders (first 100 rows)
- Re-running the app's merge/filter logic in plain Python reproduces the same
  numbers: 7,539 order lines, 646 returns, gross/refund totals identical to KPIs
- Clean data checks: 0 NaNs in the merged frames, 0 duplicate `order_item_id`,
  0 returns pointing at a missing order line, 0 returns whose `order_id`
  disagrees with their order line's `order_id`, 0 returns dated before their order
  (return lag 1–20 days, as designed)

## Minor observations (not bugs)
1. The sidebar multiselects show every value selected by default, so the
   "Category" and "Return reason" boxes look crowded — collapse them or use
   fewer defaults if presenting on a small screen.
2. The filtered-returns table is wide (12 columns) and scrolls horizontally;
   that is normal Streamlit behaviour, not an error.
3. The empty-filter case is guarded: `rate = ... if len(f) else 0.0`, so
   deselecting everything shows 0 instead of crashing.
4. Chromium could not be downloaded in this VM (Playwright CDN connection
   closed at ~90%, twice), so the screenshots were taken with Firefox instead.
   The app itself is browser-independent.
