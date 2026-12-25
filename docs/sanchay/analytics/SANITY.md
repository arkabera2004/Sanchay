# A1 numbers sanity check (F0.1)

`scripts/analytics_sanity.py` computes every A1 headline figure straight
from `data/sanchay`'s CSVs with plain pandas (no import of `analytics.py`),
so a bug shared between the rollup and this script can't hide it. Run:
`python scripts/analytics_sanity.py`.

| KPI | CSV value (independent) | API value | Formula |
|---|---|---|---|
| Stock value (point-in-time) | ₹63,339,507,769 (`stock_today.csv` × `unit_rate_rs`) | ₹63,339,507,769 | `Σ on_hand × unit_rate_rs`, `stock_today.csv` |
| 12-month consumption value | ₹121,414,622,997 (raw `imms_issues.csv`) | ₹117,856,662,248 (`sanchay_demand_monthly`'s cleaned qty) | `Σ qty × unit_rate_rs` over the trailing 12 months — the ~3% gap is demand_profiler's own dedupe/outlier-cap, expected |
| Average month-end stock value (12mo) | ₹58,971,411,247 | — (not surfaced as its own figure; it's `stock_turns`' denominator) | `avg(Σ on_hand × unit_rate_rs)` per month, `imms_stock_monthend.csv` |
| Stock turns | 2.06 (`121,414,622,997 ÷ 58,971,411,247`) | 2.00 | `consumption_value_12mo ÷ avg_month_end_stock_value_12mo` |
| Surplus value | ₹25,380,867,739 (using `sanchay_stock_policy.daily_rate`, not derivable from CSVs alone — see note) | ₹25,380,867,739 | `Σ max(0, on_hand − max_cover_days(criticality) × daily_rate) × unit_rate_rs` |
| Non-moving value | ₹22,203,947 (30 pairs, raw `imms_issues.csv`) | ₹22,203,947 (30 pairs, after the F0.1 fix below) | `Σ on_hand × unit_rate_rs` where `on_hand > 0` and 0 raw issues in 12 months |

**Note on surplus**: `daily_rate` and `days_of_cover` are forecaster outputs,
not raw CSV fields, so the sanity script reads them from `sanchay_stock_policy`
(a DB table, not a CSV) rather than re-deriving a forecast — this still
checks analytics.py's own math independently, just not against a pure-CSV
baseline for this one figure.

## Root cause found and fixed

**Stock turns (2.0) and surplus (1,915 of 2,840 pairs, 40% of value) were
never bugs.** Both check out against the independent CSV calculation above
(2.06 vs 2.00; the dataset's real median `days_of_cover` is 205 days against
a 90–180 day policy ceiling, so a majority of pairs legitimately exceeding
their max cover is a true property of this dataset, not a defect). The
"~0.19 turns" and "40% surplus looks wrong" concerns both trace to comparing
against a **point-in-time** stock value (₹6,334 Cr) instead of the
**12-month average** stock value (₹5,897 Cr) that turns is actually defined
against, and/or an order-of-magnitude slip in the consumption figure used
for the gut-check math.

**Non-moving value (₹175.2 Cr, 147 pairs) *was* a real bug - now fixed to
₹2.2 Cr, 30 pairs.** `rollup_inventory()` was reading `qty_cleaned` from
`sanchay_demand_monthly` to decide "has this pair had any issues in the
last 12 months." `demand_profiler`'s `repair_stockout_months()` zeroes
`qty_cleaned` for a month it flags as a stockout - correct for forecasting
(the model shouldn't learn "demand was 0" when the real cause was "there
was nothing left to issue"), but wrong for "is this item moving," which is
an operational question about `qty_raw` (what was actually asked for), not
a forecasting input. 120 of the 150 pairs `qty_cleaned` flagged as
non-moving had real `qty_raw` activity - stockout-repaired months, not
genuinely idle stock. Fixed by reading `qty_raw` instead of `qty_cleaned`
for this one signal in `rollup_inventory()` (`demand_profiler`/
`cleaning.py` itself is untouched - out of scope, and still correct for
its own forecasting purpose).

## Regression tests

`tests/sanchay/test_analytics_sanity.py`:
- `stock_turns` computed by `rollup_inventory`'s own inputs matches
  `consumption_value ÷ average_stock_value` within 0.5%.
- The ABC/VED rollup's total annual value equals A1's 12-month consumption
  value (both read the same `sanchay_demand_monthly` window) within 0.5%.
