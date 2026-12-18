# Progress / resume point

**Current task: S3.01 — store.py's `sanchay_*` table definitions (Stage 3 —
not started).**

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

## Known scale note

This spec explicitly expects "hundreds or thousands of commits" across 8
stages (real ML models meeting specific accuracy targets, a ~1.2M-row
synthetic data generator, a full new API, a pixel-matched frontend with 10
screens x 13 states). It will not complete in one sitting. Each stage ends
with its own `docs/sanchay/stages/STAGE-0N.md` report and a PR — treat each
stage's merge as a safe checkpoint to resume from.
