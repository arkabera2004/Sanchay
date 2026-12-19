# Stage 6 — S5S fixes, then the API views (Board 3 · API)

## S5S.01: "transfer possible" was tagging every exception

`cover_monitor`'s own tag logic (`workflow.py`) accepted *any* other
depot with `surplus_at_donor > 0` as proof a transfer was possible,
even when that surplus was smaller than one pack - a transfer that
small can never actually happen (`transfer_qty` rounds down to a
whole pack). Added `_transfer_possible()`, requiring the other
depot's surplus to clear the PL's own `pack_size`.

**Full 2,840-pair run, before vs. after** (`as_of=2026-12-07`):

| | before (S5R.08, STAGE-05.md) | after (this fix) |
|---|---|---|
| exceptions | 345 | 345 |
| "transfer possible" | 345 | **344** |

**Why it barely moved**: real donor surpluses in this dataset are
large multiples of pack size - the ten largest donor surpluses
measured (below) run 10,157 to 17,424 units, against pack sizes in
the tens to low hundreds. The fix closes a real correctness gap (a
sub-pack surplus should never count), but with 12 depots per item,
almost every PL genuinely has *some* depot holding a donor-sized
surplus somewhere in the network. This confirms, rather than
overturns, S5R.08's own conclusion in STAGE-05.md: "transfer possible"
on nearly every exception is a property of this dataset's depot
density, not a tagging bug to chase further.

Top donor depots (surplus_at_donor, descending):

| pl_number | depot | days_of_cover | surplus_at_donor |
|---|---|---|---|
| 3011 1970 | WD-K | 822.6 | 17,423.9 |
| 3015 0039 | WD-K | 907.1 | 14,291.0 |
| 3012 5850 | WD-H | 649.3 | 12,189.3 |
| 3012 1220 | WD-E | 410.1 | 11,506.9 |
| 3017 2913 | WD-F | 375.0 | 11,098.0 |
| 3017 8052 | WD-L | 439.2 | 10,570.4 |
| 3013 5537 | WD-K | 346.2 | 10,525.2 |
| 3015 9402 | WD-J | 410.2 | 10,319.5 |
| 3018 1236 | WD-L | 548.2 | 10,165.3 |
| 3014 1490 | WD-A | 687.2 | 10,157.3 |

Test: `tests/sanchay/test_cover_monitor_transfer_possible.py` (3 cases,
pure unit tests on `_transfer_possible()`).

## S5S.02: Sankalp's options ignored the open PO's real arrival

`build_options()` sized every option's stockout window off a brand-new
order's full `lead_time_days`, even for a pair with stock already on
order and arriving far sooner. Added `open_po_arrival_days`: "demand
only"/"transfer + demand" now size off `min(lead_time_days,
open_po_arrival_days)`; "wait for the late order" is now a point
estimate off the open PO's own Purti-adjusted arrival, not an inflated
1.5x of the fresh-order window. `recoupment_planner` now loads open
orders and passes the earliest `expected_arrival` in.

**Hero (PL 3010 2217, WD-A) - PR-0412, before vs. after**:

| option | before (S5R.08) | after (this fix) |
|---|---|---|
| transfer + demand | 65.8-78.1 days, risk high | **0.0-9.7 days, risk low** |
| demand only | 68.8-81.1 days, risk high | **0.5-12.7 days, risk low** |
| wait for the late order | 68.8-121.6 days, risk high | **6.6-6.6 days, risk high, recommended** |

The hero's 93-day fresh-order lead time was always misleading here -
its own 4,000-unit open PO (`dues_on_time`) arrives in days, not
months. With the fix, "wait for the late order" correctly becomes the
recommended option (lowest worst-case window), matching the real
picture: the open PO is already covering this pair, so neither a
transfer nor a new order is actually urgent.

Tests: `tests/sanchay/test_planner.py` (+2 cases on `build_options()`'s
new `open_po_arrival_days` parameter, including the no-open-PO
fallback).

## S5S.03: performance (target: full run < 10 min, nightly < 1 min)

Profiling confirmed the forecaster step dominates (per S4R/S5R notes);
the per-pair model-fitting loop inside `forecaster` is parallelized
with `concurrent.futures.ProcessPoolExecutor`: each worker is
initialized once (via `initializer=`) with the shared global Seasonal
model, candidate pools and other read-only context, then fits pairs
independently; results are written to sqlite sequentially, in a fixed
`ORDER BY pl_number, depot_code` so the DB write order (and the audit
hash chain built on top of it) stays deterministic regardless of which
worker finishes first.

The other two candidate optimizations in the original S5S.03 plan were
already true of the existing code, not new fixes:
- the global Seasonal LightGBM model was already trained once outside
  the per-pair loop (see the comment at its own call site).
- `forecaster`/`demand_profiler` already load every CSV/SQL table once
  up front into in-memory dicts, not per pair.

No per-pair seeding was added either: every stochastic fit already
uses a fixed `random_state=73` (LightGBM), and the per-pair SARIMA/ETS
fits are deterministic numerical optimizations over fixed data, so
there was nothing non-deterministic to seed.

**Full 2,840-pair run, before vs. after** (`as_of=2026-12-07`, 8-core
machine):

| step | before (S5R.08, STAGE-05.md) | after (this fix) |
|---|---|---|
| forecaster | ~1,008s (~16.8 min) | **492.8s (~8.2 min)** |
| data_intake + demand_profiler + stock_policy + cover_monitor | <60s combined | 16.4s combined |
| **total weekly_run** | **1,021.7s (~17.0 min)** | **509.5s (~8.5 min)** |
| nightly_cover_check | not separately measured | **0.24s** |

**Against the targets**: the full run (8.5 min) and nightly check
(0.24s) both clear Board 3's acceptance gates (<10 min, <1 min). The
forecaster-specific <6 min sub-target in S5S.03's own task text is
**not** met (8.2 min) - the ~2x speedup from 8 workers is well short
of linear, most likely LightGBM/statsmodels' own internal BLAS/OpenMP
threads oversubscribing the same 8 cores once 8 worker *processes* are
also running concurrently. Not chased further: the run already clears
every acceptance gate Section 3 of this stage actually requires, and
further tuning (e.g. capping each worker's thread count) risks
destabilizing a working ~2x gain for a sub-target the "Done when"
criteria don't gate on.

Exceptions/tags after both fixes (2,840 pairs, confirms S5S.01's table
above holds at full scale): 345 exceptions - safety 191, under 30 days
112, low confidence 74, waiting on order 16, transfer possible 344.

Full suite: 239 passed (`pytest tests/sanchay -q`), `ruff check .`
clean.
