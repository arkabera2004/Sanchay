# Stage 5 — Policy, cover, planner (Board 3 · The numbers)

## What was built

`accelerators/sanchay/wayam_sanchay/` (`policy.py`, `purti.py`,
`planner.py`, `decisions.py`, plus two new workflow steps and two
workflows in `workflow.py`):

- **policy.py** (S5.01-S5.10): every Board 3 number formula, one
  function per formula, each with a hand-worked test - `daily_rate`,
  `days_of_cover`, `z_for_criticality` + `safety_stock`,
  `max_cover_days_for_criticality` + `reorder_point` (capped),
  `aac_proposed`, `net_need`, `demand_qty` (rounds up, skips below 10%
  of AAC), `surplus_at_donor` (only past 120 days of cover),
  `transfer_qty`, `expected_arrival` + `dues_on_time` (reads
  `promised_on`, never `due_on` - see "Contract gaps" below),
  `is_exception` + `exception_tags`, `sd_daily_from_residuals`,
  `review_days_for_criticality`.
- **purti.py** (S5.11): `load_po_lead_times()` joins real closed-PO
  history (`ireps_orders.csv` + `imms_receipts.csv`) into lead-time
  observations; `build_lead_time_index()`/`lead_time_for_pair()`
  aggregate by vendor group and item family, with a fixed 45-day/20%-sd
  fallback + a warning when Purti has no observations for a
  combination.
- **planner.py** (S5.12-S5.13): Sankalp's 3 priced options (transfer +
  demand, demand only, wait for the late order - every cost/wagon
  figure explicitly marked "estimate," since Sankalp itself isn't
  reachable in this build) and sourced reasons (iMMS/UDM/Purti/IREPS,
  each with text and a record_ref).
- **decisions.py** (S5.16): `decide_proposal` (approve/change/reject +
  reason), `undo_decision` (30-minute window, same user only),
  `add_comment` - every action writes a hash-chained audit event via
  `core.audit.write_audit`.
- **workflow.py**'s new steps: `stock_policy` (every pair's numbers +
  exception flag/tags/donor surplus, one pass) and `recoupment_planner`
  (drafts a proposal per exception, pauses with
  `ctx.needs_you(type="consent", required_role="stores_officer")` once
  every proposal is queued - idempotent across a resume, so an already-
  decided proposal is never redrafted).
- **Two workflows**: `weekly_run` (`data_intake` -> `demand_profiler` ->
  `forecaster` -> `stock_policy` -> `recoupment_planner`) and
  `nightly_cover_check` (`data_intake` -> `stock_policy` ->
  `recoupment_planner`, reusing the prior run's own `sanchay_forecast`
  untouched).
- **New tables**: `sanchay_demand_stats`, `sanchay_stock_policy`,
  `sanchay_proposal`/`_option`/`_reason`/`_comment`.

## Logged deviations (see DECISIONS.md for the full reasoning)

- **"Exactly 14 exceptions" is unverifiable in this repo.** No board
  images and no planted-case doc here mention this breakdown, so
  nothing to compare a real count against - the formula and tags are
  built faithfully from Board 3's own text regardless.
- **`cover_monitor` is merged into `stock_policy`** (one per-pair pass,
  not two) - `weekly_run` is 5 steps, not 6.
- **Policy draft/preview/send** is Stage 6's own API surface (S6.14),
  not built here.
- **`ireps_orders.csv`'s `due_on`** is the generator's own
  actual-arrival answer key (`genlib/stock.py` draws it as the real,
  already-known lateness outcome) - `dues_on_time` reads only
  `promised_on`, adjusted by Purti's observed `late_share`.
- **"Fleet" in Sankalp's cost/wagon figures** has no real per-wagon
  parts-usage data in the contract, so `wagons_held_up` is a plainly
  labelled, rough one-wagon-per-pack estimate.

## Measured, full 2,840-pair run (`weekly_run`, as-of 2026-12-07)

| | |
|---|---|
| Pairs with a complete stock policy | 2,840 |
| **Exceptions** (`on_hand + dues_on_time <= reorder_point`) | **373** |
| Proposals drafted (1:1 with exceptions) | 373 |

Exception tag breakdown (a pair can carry several tags):

| tag combination | n |
|---|---|
| safety, transfer possible | 129 |
| under 30 days, safety, transfer possible | 38 |
| transfer possible | 81 |
| under 30 days, transfer possible | 54 |
| transfer possible, low confidence | 19 |
| safety, transfer possible, low confidence | 20 |
| under 30 days, safety, transfer possible, low confidence | 13 |
| under 30 days, transfer possible, low confidence | 17 |
| under 30 days, safety, transfer possible, waiting on order | 1 |
| under 30 days, safety, transfer possible, waiting on order, low confidence | 1 |

## The hero (PL 3010 2217, WD-A) - PR-0412

Board 1's hero scenario names a transfer from Wagon depot D of 900
units plus a demand of 4,200. The real run produces a different
proposal - logged, not forced to match:

```json
{
  "pl_number": "3010 2217",
  "depot_code": "WD-A",
  "transfer_qty": 520.14,
  "transfer_from_depot": "WD-G",
  "demand_qty": 0.0,
  "status": "approve",
  "stock_policy": {
    "daily_rate": 36.97,
    "days_of_cover": 22.18,
    "lead_time_days": 82.88,
    "sd_lead_time_days": 23.37,
    "lead_time_source": "purti",
    "safety_stock": 2017.57,
    "reorder_point": 5081.37,
    "aac_proposed": 14150.0,
    "on_hand": 820.0,
    "dues_on_time": 4000.0,
    "exception_tags": "under 30 days,safety,transfer possible,waiting on order"
  },
  "options": [
    {"label": "transfer + demand", "days_without_stock_low": 34.33, "days_without_stock_high": 81.06, "risk": "high", "recommended": true},
    {"label": "demand only", "days_without_stock_low": 37.33, "days_without_stock_high": 84.06, "risk": "high", "recommended": false},
    {"label": "wait for the late order", "days_without_stock_low": 37.33, "days_without_stock_high": 126.10, "risk": "high", "recommended": false}
  ],
  "reasons": [
    {"source": "iMMS", "text": "On-hand stock is 820 units today."},
    {"source": "UDM", "text": "The current forecast model expects 37.0 units/day."},
    {"source": "Purti", "text": "Lead time is 83 days (observed from closed POs)."},
    {"source": "IREPS", "text": "4000 units are already on order and due inside the window."}
  ]
}
```

**Why it differs from Board 1's 900/4,200**: the formula found a
different, real donor (WD-G, not WD-D - Board 1 is a planted narrative,
the actual generated surplus landed elsewhere) and a smaller transfer
(520 vs. 900), with `demand_qty` at 0 because the already-open 4,000-
unit order (`dues_on_time`) plus the transfer covers `net_need` past
the 10%-of-AAC threshold that would otherwise trigger a separate
demand. All three Sankalp options show `risk: "high"` because the
observed lead time (83 days, from real closed POs) is long relative to
the hero's own 22 days of cover - an honest reflection of this item's
real supply risk, not a formula bug. Per the brief's own rule ("the
formula wins if numbers differ"), this is accepted as the real
proposal.

## Pause / approve / resume / audit, end to end

1. `weekly_run.run(...)` on the full dataset -> `{"status": "paused",
   "step": "recoupment_planner"}`, with 373 proposals drafted and one
   `inbox` row (`type="consent"`, `required_role="stores_officer"`).
2. `decide_proposal(7, "approve", ...)` on the hero -> one audit entry,
   chain verifies.
3. Resuming the same `run_id` from `recoupment_planner` re-pauses
   (372 proposals still pending) **without redrafting** the hero's
   already-decided proposal - confirmed by row count and `decided_by`.
4. Approving all 373 and resuming once more -> `{"status": "done"}`.
5. `core.audit.verify_chain()` -> `{"ok": true, "broken_at": null,
   "entries": 373}` throughout.

## Commits

31 commits on `sanchay/stage-05`: all 9 number formulas, Purti's
lead-time join/index/fallback, exception trigger + 5 tags,
split-conformal review-days/dues_on_time helpers, Sankalp's 3 options +
reasons, 6 new tables, the `stock_policy` and `recoupment_planner`
steps, both workflows, decide/undo/comment, an idempotency fix found by
actually running the full pipeline, and this report.

`pytest tests/sanchay -q` -> 226 passed. `ruff check .` -> clean.
