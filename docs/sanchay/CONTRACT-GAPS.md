# Contract gaps

Things the current data contract (the Board 5 generator's CSV outputs,
standing in for real CRIS extracts) doesn't give Stage 3+ enough to do
properly, logged here instead of worked around inside `wayam_core` or
faked with a guess. See the "never change wayam_core" rule (Section 0.5).

## No days-at-zero-stock signal for stockout repair (S3.05, S3.09)

`repair_stockout_months()` (Board 4 step 1) needs, for each pair-month,
how many days that pair sat at zero on-hand stock - that's what decides
whether a month's low issue total is a real demand drop or just "there was
nothing left to issue." The generator's outputs don't expose this at
monthly granularity: `imms_stock_monthend.csv`/`imms_stock_today.csv` are
point-in-time snapshots, and `udm_ledger.csv` only has transaction events
(issue/return/transfer), not a running balance. Reconstructing a full daily
stock curve per pair (opening balance + every transaction in order) would
give it, but that's a bigger job than Stage 3's own scope.

`groundtruth_events.csv` does carry exactly this ("lost_demand" months) -
but using it would mean the profiler reads its own answer key, which
defeats the point of the validation it's there to support.

Current state: `demand_profiler` (accelerators/sanchay/wayam_sanchay/
workflow.py) passes an all-zero `days_at_zero` vector, so stockout repair
is effectively a no-op until this is addressed - either by reconstructing
the daily stock curve, or by a real CRIS extract that exposes it directly.
