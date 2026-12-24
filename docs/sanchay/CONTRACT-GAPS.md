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

## No `rakes_examined` column for the Seasonal model's fleet features

Board 4's Seasonal feature set asks for `wagons_based` *and*
`rakes_examined` per depot/month. The generator's `fleet_holdings.csv`
only carries `wagons_based` - there's no rake-examination signal
anywhere in the data contract (`genlib/fleet.py` never generates one).
`seasonal_exog.py` (S4R.06) uses `wagons_based` plus the overhaul
schedule (this month, +1, +2) and leaves `rakes_examined` out rather
than inventing a column or tuning the generator to add one. If a real
signal is ever added upstream, wire it in here.

## `ireps_orders.csv`'s `due_on` is the generator's own actual-arrival answer key

`genlib/stock.py` sets `due_on = promised_on + overrun` where `overrun`
is the *real, already-drawn* lateness for that specific PO - it's not
a planning input, it's literally when the order will actually arrive
in the simulation (used by `stock.py` itself to post the receipt). A
real planner at `as_of` can only ever know `promised_on`; using
`due_on` to decide whether an order will land inside a window would be
reading the answer key. `policy.py`'s `dues_on_time()`/
`expected_arrival()` (S5.10) read only `promised_on`, adjusted by
Purti's own observed `late_share` for that vendor-group/family, not
`due_on`.

## `core/api.py` has no `/runs/{id}/resume`, `/inbox`, `/inbox/{id}/decide`, or `/cost`

Stage 6's S6.19 (board-03) asks to "confirm" these core passthrough
endpoints already work. Only `GET /runs`, `GET /runs/{run_id}`,
`GET /audit`, and `GET /audit/verify` actually exist in
`core/api.py`. `core.Workflow.run()` already supports resuming (pass
the same `run_id` with `start_from=`) and `core/db.py` already has an
`inbox` table (written by `ctx.needs_you`), so the underlying
mechanics exist - there just isn't an HTTP route for them yet, and
there is no "cost" concept anywhere in the core shim (no token/dollar
tracking exists to expose). S6.01/S6.09 build the sanchay-side routes
that wrap these directly (`POST /sanchay/runs` wraps `Workflow.run()`,
`POST /sanchay/proposals/{id}/decide` wraps `decide_proposal()` and
writes its own audit event), so Stage 6 does not block on this gap.
Logged for whoever eventually wires a `/cost` concept into `core/`,
and whoever wants `/runs/{id}/resume`/`/inbox...` exposed at the core
level rather than only through sanchay's own routes.

## `POST /sanchay/runs`'s `sync=false` and `run_cap_usd` aren't backed by real mechanics

Board 3's API table asks for `?sync=true` to wait and `sync=false` to
return immediately, plus a `run_cap_usd` budget field. There is no
background task runner in `core/` (`Workflow.run()` blocks until
done/paused/failed) and no cost-tracking concept anywhere in the shim
(see the `/cost` gap above). `create_run()` (`wayam_sanchay/api.py`)
accepts and validates both fields so the request shape matches the
board, but `sync=false` behaves identically to `sync=true` and
`run_cap_usd` is accepted without being enforced. Revisit once core
gains a real async runner and a cost-tracking concept.

## ~~`GET /sanchay/home` has no per-pair forecast accuracy to read~~ — closed

`get_home()` now calls `get_accuracy(weeks=12)` directly and returns
its `sanchay_accuracy_pct`/`aac_accuracy_pct` as
`sanchay_accuracy_pct_12w`/`aac_accuracy_pct_12w` on `HomeOut` - this
reads `sanchay_backtest`'s already-persisted rows (built by S6.13),
so no forecasting happens in the request.

## `core.Workflow.run()` doesn't set `ended_at` on a paused run

Only the `done` and `failed` paths set `runs.ended_at`; `paused`
(the `ctx.needs_you` path) updates `status` only. Screen 01 shows
"Run finished HH:MM" even while 14 items await a decision, implying
the run should read as finished once processing completes, not only
once every proposal is resolved. `get_home()`'s `run_finished_at`
reads `ended_at` as stored, so it's `null` for a currently-paused run.
Not fixed here (a `core/` change); logged for whoever touches
`Workflow.run()` next.

## ~~`GET /sanchay/items/{pl}/{depot}`'s similar-item block (New pattern) isn't built~~ — closed

`forecast_new()` (`forecasters/new.py`) already attached its chosen
`(key, similarity)` analogs to `ForecastResult.drivers` (`dict(analogs)`),
and `forecaster()` (`workflow.py`) already persists `drivers` to
`sanchay_demand_stats.drivers_json` for every pair, New included - no
forecaster/workflow/store change was actually needed. `get_item_detail()`
now reads that column when `pattern == "New"`, picks the top analog,
looks up its item row and 24-month history, and returns a
`similar_item` block (analog PL/description, similarity, same-wagon-
use/family/vendor-group flags, a reason sentence, and its history for
the dashed "similar item" chart line - screen `04-b`, state S07).

## Rights have no real auth underneath (resolved by S6.17, with this caveat)

`current_identity()` (`wayam_sanchay/api.py`) trusts `X-Role`/
`X-Depot` headers as given - there's no login, token or session
anywhere in this build, so a caller can claim any role/depot. This
matches every other field a caller sends (nothing in this build is
authenticated), but it means S6.17's rights are only as real as
whatever sits in front of this API in a real deployment (a gateway or
the real wayam_core would need to set these headers from a verified
session, not let the client set them directly).

## `POST /sanchay/policy/draft/send` doesn't post to core's `inbox`

Board 3 S6.14 wants "send for approval" to notify the controlling
officer. `core/db.py`'s `inbox` table requires a non-null `run_id` -
it's scoped to a run's own `ctx.needs_you` consent gate, not a
freestanding administrative action. `send_policy_draft()`
(`wayam_sanchay/api.py`) records the action as an audit event instead
of fabricating a fake run_id to satisfy the schema. Revisit once
core's inbox (or a new notification concept) supports entries that
aren't tied to a run.

## Fixture mode (S6.18) doesn't cover every endpoint, and s13 isn't distinguishable from s01/s02

Fixtures are wired into `home`, `items`, `snapshot`, `item_detail`,
`ask`, and `proposals/{id}` (the endpoints the 13 state screens
actually exercise) - `exceptions`, `depots`, `accuracy`, `policy`, and
`sources` have no fixture wiring yet; add `state=` there the same way
if the frontend's own tests need them. Separately, `HomeOut` has no
run-status field, so s13 ("run failed") and s01/s02 ("no run yet")
use the same shape (`run_finished_at: null`) - genuinely
indistinguishable under the current schema. Revisit if the frontend
needs to tell them apart (would mean adding a `run_status` field to
`HomeOut` and to real `get_home()`, not just the fixture).

## "Use last week's forecast" (S13 retry action) has no backend support

`ref/S13` (Weekly run failed) shows two recovery actions on a failed
run: "Retry from {step}" and "Use last week's forecast". Only the
first exists anywhere in core/wayam_sanchay - it resumes the same
workflow from its failed step (now wired, Stage 09 P4). The second
implies a materially different path: skip the Forecaster step
entirely and reuse the previous successful run's forecast/stock_policy
outputs for this run. No step, workflow branch, or stored "last good
forecast" concept exists to do that. The frontend button is disabled
with a tooltip pending this. Real work needed: a way to fetch the
most recent `forecaster`/`stock_policy` step_outputs for a given
data_dir and splice them into a new run as if those steps had just
run, skipping their re-execution.

## `runs.ended_at` is never set for a paused run

`core/workflow.py` only writes `ended_at` on the `UPDATE runs ...`
statement for the `done` and `failed` terminal states (lines ~158-181)
- the `paused` branch (`NeedsYou`) only flips `status`, not `ended_at`.
But `ref/01 Home` shows a "Run finished HH:MM" badge even while a run
is paused awaiting the officer's decision - from the officer's view,
the automated part of the run really did finish; it's just waiting on
them now, not mid-step. Fixing this correctly belongs in core/
(`CORE_SHIM.md` says don't edit core/ beyond that doc), so instead
`accelerators/sanchay/wayam_sanchay/api.py::_last_node_ended_at` reads
the last `done` row in `node_runs` for that run_id as a same-effect
fallback when `runs.ended_at` is null and the run is paused. If core/
later sets `ended_at` on pause itself, this fallback becomes a no-op
and can be deleted.

## Live run polling can't observe "running" from a second viewer

`RunLivePoller` (added Stage 09 P8) correctly polls every 2s and stops
on done/failed/paused, per Board 2's interaction rule - but
`POST /sanchay/runs` has no real async mode (`sync=false` "always
behaves like `sync=true`: no background task runner exists in core",
already logged above this entry). A run's `status` is only ever
`running` for the duration of the single blocking request that started
it, so a second browser tab/session polling the same run will only
ever see it jump straight from not-yet-started to its terminal state -
there's nothing to usefully show mid-run today. The frontend is ready
for this the moment core/ gains a real async runner; until then, this
is an honest implementation of the UI contract, not a working live-
progress illusion.

## Running pytest against the main repo clobbers the shared dev database

`tests/sanchay`'s fixtures write to `var/sanchay.db` - the SAME file
the manually-running dev backend (`uvicorn api.main:app --port 8010`)
reads from. Running `pytest tests/sanchay` (even `-k <filter>`) in the
main repo while a dev server is up silently replaces real generated
data with whatever the last test left behind (e.g. a tiny synthetic
set with 0 exceptions), breaking every e2e test and manual screenshot
that follows until `rm -rf var/ && generate.py` + a fresh weekly run.
This happened twice in this session. Rule going forward: run the
Python test suite only in the isolated verify worktree (`git worktree
add /tmp/sanchay-verify ...`), never in the main repo while screenshots
or e2e runs are in progress - if backend code needs a live retest,
restart the dev server and hit it with `curl`/Playwright instead of
`pytest`.

## "Previous runs" table has no exceptions count (ref/07)

`ref/07`'s "Previous runs" table has a DATE / DURATION / EXCEPTIONS /
STATUS column set; `CoreRun` (core/, `GET /runs`) only carries
`id, kind, status, started_at, ended_at, params` - no exception count
per historical run. Computing one retroactively means re-running
exception detection against that run's `as_of` snapshot, which core/
doesn't store a pointer to per run today. Logged rather than faked;
the frontend table (Stage 09 P9) keeps DATE / DURATION / STATUS only
until core/ gains a real per-run exception count.

## Stock policy "Review" cadence isn't a real editable field (ref/09)

`ref/09`'s Service level table has a custom-select dropdown per row for
review cadence (Weekly/Every two weeks/Monthly), implying it's part of
the draft a stores officer edits. Today `CRITICALITY_META.review` is a
hardcoded display string per criticality class in `Policy.tsx` - not
backed by any policy field, not editable, and `savePolicyDraft`/
`sendPolicyDraft` have nowhere to send a changed value. Making it a
real editable field needs a new column on the policy schema plus
draft/approve plumbing - real feature work, not a frontend-only P9
visual fix. Logged rather than faking a dropdown that doesn't save
anything.

## Proposal Timeline is missing "Shortage detected" / "Options priced" rows (ref/05, ref/S10)

`ref/05` and `ref/S10`'s Timeline card has 4-5 rows: shortage
detected, proposal drafted, options priced, the decision, and (for
approved transfers) a pending "Demand raised in iMMS" row. `GET
/sanchay/proposals/{id}` only returns `created_at` and
`decided_at/decided_by` - there's no stored timestamp for when the
shortage was first detected or when Sankalp finished pricing options,
so the frontend (`DecisionPanel.tsx`'s Timeline card) can only ever
show 2 of the 4-5 ref rows. Adding the other timestamps means the
weekly-run pipeline recording them against the proposal row at
creation time - real pipeline work, not a frontend display fix.
Logged rather than fabricating timestamps.

## Sidebar identity doesn't reflect the viewing officer (ref/S12)

`ref/S12`'s sidebar footer shows "Depot Officer / Wagon depot D
stores" - a different depot's officer, viewing someone else's
proposal read-only. The app has no real multi-identity/login system
(`X-Role`/`X-Depot` headers are hardcoded in `sanchayProduct.identity`
and sent in every `apiGet` call), so the sidebar always shows the one
configured "Stores Officer / Wagon depot stores" regardless of which
proposal's rights are being evaluated. Showing a different officer in
the sidebar for the S12 preview would mean faking an identity the
session doesn't actually have - logged rather than hardcoded.

## Vendor on-time % vs promised_on is near-zero for every vendor (A4 analytics)

`ireps_orders.csv`'s `due_on` is never before `promised_on` (the
generator adds a 5-35 day overrun to get `due_on` from `promised_on`
when a vendor "runs late", else 0), and `imms_receipts.csv`'s
`received_on` is always `due_on` plus a further 0-12 random days,
regardless of vendor reliability (`data/sanchay/genlib/stock.py`). So
`delivered_on <= promised_on` is true for only ~0.5% of deliveries
across every vendor, reliable or not - `on_time_pct` as literally
specified ("delivered_on vs promised_on") can't tell vendors apart on
this dataset. `avg_delay_days` does (reliable vendors average ~11 days
late, unreliable ~19), so A4's reliability band (Good/Watch/Poor) is
computed from `avg_delay_days` instead of `on_time_pct` - see
`docs/sanchay/analytics/DESIGN.md`'s A4 note. `on_time_pct` is still
computed and returned as specified; only the band's source changed.
Not a generator bug to fix here (out of scope) - logged rather than
shipping a band that reads "Poor" for all 139 vendors.
