# Progress / resume point

**Current task: S4R.15 — Steady's SES-vs-damped-trend-ETS AICc check
(confirm it, per Board 4). S4R.01-S4R.14 are done and wired in on
`sanchay/stage-04` (PR #11 still open): the accuracy-measurement fix,
and Seasonal's full model rework (one global LightGBM, fleet/overhaul
exog, categoricals, SARIMA challenger per pair, conformal range
widening) - trained once per run inside workflow.py's `forecaster`
step and measured by run_accuracy.py. Steady/Lumpy/New are still the
Stage-4-first-pass models; S4R.15-21 rework them next.**

Stage 0 complete (legacy move, branch setup — see DECISIONS.md for the
branch-naming workaround). Stage 1 complete and merged (`core/` shim: step
decorator, Workflow, hash-chained audit, llm fallback, /runs + /audit +
/audit/verify). Stage 2 complete and merged (the full synthetic data
generator — 12 depots, 180 vendors, 260 items, 2,840 pairs, 36 months of
demand/stock/order history, the hero + 9 named planted cases, policy.json,
3 connector-failure variants, hard self-checks — see
docs/sanchay/stages/STAGE-02.md for proof numbers).

Also done mid-build (user request, not a numbered task): a comprehensive
root `README.md`.

Next: Stage 3 — intake and profiler (store.py's tables, analysis.py's
loaders/cleaning/pattern-labelling, the data_intake + demand_profiler
steps).

This is a large, multi-session rebuild (handoff Boards 1-6, two-part prompt,
Stages 1-8). Work proceeds stage by stage, tiny atomic commits, PR per stage
merged `--no-ff` into `sanchay`, per Section 0.3. If interrupted, read this
file + PLAN.md + DECISIONS.md and resume at the first unchecked PLAN.md task.

## Log

- 2026-12-18: Received the full two-part handoff prompt (Section 0 + Part A
  Stages 1-6 + Part B Stages 7-8) plus 10 design screens and 13 states as
  screenshots. Confirmed no existing "Wayam Accelerators Backend" repo on
  this machine (`find ~ -path "*accelerators/purti*"` and
  `find ~ -name CONTRACT.md -path "*docs*"` both empty) — proceeding in this
  repo per the handoff's own fallback (Section 0.2).
- Saved all design references to `docs/sanchay/design/screens/` (12 files)
  and `docs/sanchay/design/states/` (13 files), plus `docs/sanchay/handoff/SPEC.md`.
  Three commits (one per folder, per Section 0.2 step 1).
- Wrote `PLAN.md` (full task checklist) and this file.
- Next: S0.04 (move legacy code), S0.05 (branch setup), then Stage 1 scaffold.
- 2026-12-19: Stage 4R started on top of the already-open `sanchay/stage-04`
  (PR #11). Found Stage 4's measured "45.4% overall" used the mean of each
  pair's own accuracy instead of Board 4's pooled-WAPE definition - see
  DECISIONS.md's "Stage 4R" entry. Fixed: `accelerators/sanchay/eval/
  accuracy.py` (S4R.01, pooled/floored/Lumpy-3-month/New-filter) and
  `eval/run_accuracy.py` (S4R.02, full-run CLI with `--full`). Re-measured
  on the same 160-pair seed-73 sample (S4R.04): overall 73.1% pooled vs.
  45.4% mean-of-pairs before, Lumpy 20.9% vs. 4.1% - see STAGE-04.md's
  "Before" table. None of Board 4's four targets are met yet. Not done in
  this pass: S4R.03 (the oracle/ceiling check - needs the generator to
  persist each pair's PatternParams for eval-only reading, not just the
  pattern label it already exposes) and S4R.05-S4R.24 (the actual Board 4
  model rework: one global LightGBM w/ fleet+overhaul features for
  Seasonal, a SARIMA challenger per pair, Croston-SBC/TSB winner-takes-pair
  for Lumpy, split-conformal ranges, Board 4's weighted similarity formula
  for New) or Stages 5-6 (policy/planner/API) - all genuinely multi-session
  work per the scale note below, not attempted here to avoid a rushed/fake
  pass at real ML modeling.
- Next: S4R.03 (persist PatternParams to an eval-only CSV in generate.py,
  then the oracle ceiling check) or straight to S4R.05 (Seasonal feature
  builder) - either is a reasonable next task; PLAN.md's checklist is the
  tie-breaker if resuming cold.
- 2026-12-19 (cont.): Built and wired in Seasonal's full Board 4 rework
  (S4R.05-S4R.14): `seasonal_features.py` (lags/rolling/monsoon),
  `seasonal_exog.py` (fleet/overhaul, `rakes_examined` logged as a
  contract gap), `seasonal_categories.py` (family/criticality/depot),
  `seasonal_global.py` (the one global LightGBM model - training frame,
  train/save/load, recursive forecast, grouped SHAP), and
  `seasonal_challenger.py` (SARIMA challenger, per-pair winner,
  conformal range widening, a safe fallback wrapper) - then wired both
  into `workflow.py`'s `forecaster` step (trained once per run) and
  `eval/run_accuracy.py` (scored on the global model's own backtest
  window). Re-measured (same 160-pair sample): Seasonal pooled accuracy
  70.3% -> 74.6% (target 87%, not met), range coverage 59.0% -> 75.3%
  (target band 78-84%, close). Steady/Lumpy/New untouched. 10 commits,
  all pushed; `pytest tests/sanchay -q` -> 143 passed; `ruff check .`
  clean. See STAGE-04.md's "After" table and DECISIONS.md.
- Next: S4R.15-19 (Steady AICc confirmation, Lumpy Croston-SBC/TSB
  winner-takes-pair + split-conformal range, New's weighted similarity
  formula), S4R.20-21 (store winner/challenger scores per pair, 12-origin
  confidence bands replacing the 2-origin shortcut), then S4R.22-24 (the
  ceiling check and the final Before/After/Ceiling decision pass) before
  Stage 5 (policy/planner) and Stage 6 (API) - all still ahead, per the
  scale note below.

## Known scale note

This spec explicitly expects "hundreds or thousands of commits" across 8
stages (real ML models meeting specific accuracy targets, a ~1.2M-row
synthetic data generator, a full new API, a pixel-matched frontend with 10
screens x 13 states). It will not complete in one sitting. Each stage ends
with its own `docs/sanchay/stages/STAGE-0N.md` report and a PR — treat each
stage's merge as a safe checkpoint to resume from.
