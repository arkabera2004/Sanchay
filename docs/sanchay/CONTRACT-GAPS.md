# Contract gaps

Things the current data contract (the Board 5 generator's CSV outputs,
standing in for real CRIS extracts) doesn't give Stage 3+ enough to do
properly, logged here instead of worked around inside `wayam_core` or
faked with a guess. See the "never change wayam_core" rule (Section 0.5).

## ~~No days-at-zero-stock signal for stockout repair~~ — closed (S3.F2/S3.F3)

`repair_stockout_months()` (Board 4 step 1) needs, for each pair-month,
how many days that pair sat at zero on-hand stock - that's what decides
whether a month's low issue total is a real demand drop or just "there was
nothing left to issue." `imms_stock_monthend.csv` now carries a real
`days_at_zero` column (`genlib/stock.py`'s `_days_at_zero_in_month()`, a
day-level depletion approximation over each month's opening stock, demand
rate, and any mid-month receipt - not a full daily re-simulation, but a
real per-month count rather than the generator's own answer key). Every
`groundtruth_events.csv` lost-demand month has `days_at_zero > 0` (S3.F2's
test). `demand_profiler` (accelerators/sanchay/wayam_sanchay/workflow.py)
reads it and passes it to `repair_stockout_months()` as of S3.F3.
