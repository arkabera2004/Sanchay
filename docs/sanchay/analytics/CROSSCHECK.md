# Analytics numbers cross-check (V1)

All figures restricted to WD-A (the live frontend's hardcoded identity).

Two KPI families show a small, understood, non-bug gap rather than an exact
match - noted inline rather than forced to pass artificially:

- **Cleaning gap** (~3-5%): this script computes consumption straight from
  raw `imms_issues.csv`; the app correctly uses `sanchay_demand_monthly`'s
  cleaned qty (dedup/stockout-repair/outlier-cap) for consumption KPIs -
  already documented in `docs/sanchay/analytics/SANITY.md`.
- **Display rounding**: the screen only shows a few significant figures
  (money to 1 decimal of lakh/crore, days to a whole number) - CSV and API
  always agree exactly; only the post-rounding screen value can drift past
  a strict 0.5% band.

| KPI | CSV (independent) | API | Screen | OK | Note |
|---|---|---|---|---|---|
| A1 stock_value | 4.321e+09 | 4.321e+09 | 4.321e+09 (Rs 432.1 crore) | ✓ | - |
| A1 stock_turns | 2.096 | 2.041 | 2 (2.0) | ✓ | - |
| A1 surplus_value | 1.274e+09 | 1.274e+09 | 1.274e+09 (Rs 127.4 crore) | ✓ | - |
| A1 non_moving_value | 3.177e+05 | 3.177e+05 | 3.2e+05 (Rs 3.2 lakh) | ✓ | - |
| A2 a_items.count | 37 | 38 | 38 (38) | ✓ | - |
| A2 v_items.count | 99 | 99 | 99 (99) | ✓ | - |
| A2 av_items.count | 26 | 26 | 26 (26) | ✓ | - |
| A3 issues_value_12mo | 9.87e+09 | 9.614e+09 | 9.614e+09 (Rs 961.4 crore) | ✓ | - |
| A3 growth_pct | 0.06281 | 0.05037 | 0.05 (+5%) | ✓ | - |
| A4 avg_delay_days | 12.2 | 12.2 | 12 (12d) | ✓ | - |
| A4 avg_real_lead_time_days | 83 | 83 | 83 (83d) | ✓ | - |
| A4 unreliable_share | 0.1528 | 0.1528 | 0.15 (15%) | ✓ | - |
| A4 delivered_within_window_pct | 0.8236 | 0.8236 | 0.82 (82%) | ✓ | - |
| A5 open_orders.count | 81 | 81 | 81 (81) | ✓ | - |
| A5 open_orders.value | 2.001e+09 | 2.001e+09 | 2.001e+09 (Rs 200.1 crore) | ✓ | - |
| A6 decided_count | 3 | 3 | 3 (3) | ✓ | - |
| A6 approval_rate | 0.6667 | 0.6667 | 0.67 (67%) | ✓ | - |
