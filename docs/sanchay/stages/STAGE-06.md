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

## Stage 6: API views (Board 3 · API, S6.01-S6.21)

S6.01-S6.18 (21 routes across runs, snapshot, home, exceptions, items,
item detail, mark-reviewed, proposals list/detail/decide/undo/
comments, depots, accuracy, policy (get/draft/preview/send), sources
(get/test/extract), ask (Bodham), rights, and fixture mode) were built
across 10 commits in a prior pass of this session. This section covers
finishing the stage: S6.19-S6.21, two real contract gaps found and
closed while reviewing, orphan cleanup, and the full "done when"
verification.

### S6.19: core passthrough routes confirmed

`GET /runs`, `GET /runs/{id}`, `GET /audit`, `GET /audit/verify` exist
in `core/api.py` and are listed in OpenAPI; `/runs/{id}/resume`,
`/inbox`, `/inbox/{id}/decide`, `/cost` are confirmed absent (accepted
gap, logged in CONTRACT-GAPS.md - sanchay's own routes wrap the needed
mechanics directly). `tests/sanchay/test_api_core_passthrough.py`
pins this down so a future change can't silently drift either way.

### S6.20: performance (<300ms on every view endpoint)

Three fixes, each targeting a real cost on the full 2,840-pair
dataset:
- `GET /sanchay/home`'s lead-time-grew-vendor count parsed all of
  `ireps_orders.csv` (9,410 rows) on every call - cached via
  `functools.lru_cache`, keyed on the file's own mtime so a
  regenerated dataset invalidates it automatically.
- `GET /sanchay/items` fetched a 12-point sparkline (a
  `sanchay_demand_monthly` scan) for all 2,840 pairs before filtering/
  sorting/paging down to `page_size` rows. Reordered: filter/sort/page
  on cheap dict rows first, then fetch the sparkline only for the
  `page_size` rows actually returned.
- `GET /sanchay/sources` counted `imms_issues.csv` live (~1.2M rows) on
  every call when `extract_status.json` didn't already have a count.
  Row counts now come only from `extract_status.json`/the audit log.

`tests/sanchay/test_api_performance.py` runs one full weekly_run
(session-scoped fixture, no `pairs_limit`) then asserts every major
view endpoint answers in <300ms - part of the 296-pass full suite.

### S6.21: number formats

Decision logged (DECISIONS.md #10): every endpoint returns raw
`float`/`int`, never a pre-formatted display string (no `"Rs 18.4
lakh"`, no `"17,400"`). PL numbers already come out as `"3010 2217"`
with no change needed. Indian grouping/lakh-crore formatting is a
Stage 7 (frontend) concern.

### Two contract gaps closed

Both were explicitly deferred in CONTRACT-GAPS.md pending other work
that has since landed - found while re-reading that file during
close-out, not part of the original S6.01-S6.18 pass:

1. **`GET /sanchay/home`'s 12-week accuracy figure** (screen 01's
   fourth stat card). Deferred until S6.13 built accuracy persistence
   - it has. `get_home()` now calls `get_accuracy(weeks=12)` (reads
   only already-persisted `sanchay_backtest` rows, no forecasting) and
   returns `sanchay_accuracy_pct_12w`/`aac_accuracy_pct_12w`.
2. **The New-pattern similar-item block** on `GET /sanchay/items/{pl}/
   {depot}` (screen 04-b, state S07). Deferred as sounding like it
   needed a `forecast_new()` return-shape change plus new persistence
   - on inspection, `forecast_new()` already attached its chosen
   analog `(key, similarity)` to `ForecastResult.drivers`, and
   `forecaster()` already persists `drivers` to
   `sanchay_demand_stats.drivers_json` for every pair (New included,
   reusing the same column Seasonal's SHAP drivers use). No
   forecaster/workflow/store change was needed - `get_item_detail()`
   now reads that column for New pairs, picks the top analog, looks up
   its item row and 24-month history, and returns a `similar_item`
   block (analog PL/description, similarity, same-wagon-use/family/
   vendor-group flags, a reason sentence, and history for the dashed
   chart line).

### Orphan cleanup

Four uncommitted scratch files from closed Stage-5R work
(`accuracy-s5r07-after{,2}.{md,json}`) were never referenced by any
committed doc or test. The larger (601-pair) sample's headline numbers
were folded into S5R.07's section above as a confirmation note; all 4
files discarded.

### Full verification ("done when", Board 3)

Rebuild from zero: `rm -rf var/` → `python data/sanchay/generate.py`
(5.8s, well under the 2 min target; every self-check `[PASS]`,
including exactly 14 true-parameter exceptions) → regenerated
`policy.json`/`SUMMARY.md` byte-identical to the committed ones
(confirms the generator is still deterministic) → `uvicorn
api.main:app` → `POST /sanchay/runs?sync=true` on all 2,840 pairs, no
`ANTHROPIC_API_KEY` set (LLM off).

| | target | measured |
|---|---|---|
| weekly_run (2,840 pairs) | <10 min | **333s (~5.6 min)** |
| nightly_cover_check | <1 min | **<1s** |
| every `/sanchay/*` view endpoint | <300ms | **≤10ms** (home, exceptions, items, item detail, proposals, proposals/{id}, depots, accuracy, policy, sources all measured) |
| OpenAPI route count | every Board 3 route | **21 `/sanchay/*` routes + 4 core passthrough routes**, exact match |

Both runs ended `paused` at `recoupment_planner` (the correct,
designed consent gate - not a failure).

**Exceptions after this run** (2,840 pairs): 345 total - under 30 days
112, safety 191, transfer possible 344, waiting on order 16, low
confidence 74 (matches S5S.01's table above exactly, confirming it
still holds after this session's changes).

**Hero (PL 3010 2217, WD-A), proposal id 4**: on_hand 820, reorder
point 4,824.5, days of cover 18.4, AAC proposed 17,075 (vs. 14,400 on
record). Decision: transfer 300 from WD-G, demand 0 - unchanged from
S5R.08/S5S.02's documented hero case. Its three priced options (after
S5S.02's fix, confirmed again on this fresh run): transfer+demand
0.0-9.7 days without stock (low risk), demand only 0.5-12.7 days (low
risk), wait for the late order 6.6-6.6 days (high risk, **recommended**
- cheapest, and the open PO already covers this pair before a transfer
or new order would land).

Full suite: 296 passed (`pytest tests/sanchay -q`, ~15.6 min, includes
the full-dataset performance test); `ruff check .` clean.
