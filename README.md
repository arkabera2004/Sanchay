# Sanchay — CRIS Procurement Intelligence

Sanchay is a demand-and-inventory intelligence accelerator for Indian
Railways stores (CRIS). It reads nightly extracts from iMMS, UDM and IREPS,
forecasts demand per item-depot pair, computes stock policy (safety stock,
reorder points), raises exceptions for items at risk, and drafts priced
transfer/demand proposals for a stores officer to approve, change or reject.
Everything is read-only against the real stores systems in this phase —
nothing is ordered or moved without that approval.

This repo is being rebuilt from a detailed Developer Handoff (10 reference
screens + 13 UI states, exact data-generation and forecasting specs). **The
rebuild is in progress** — see "Current status" below before assuming
anything described here is finished.

## Current status

Check `docs/sanchay/PROGRESS.md` for the live resume point and
`docs/sanchay/PLAN.md` for the full task checklist (every task across all 8
build stages, checked off as it lands). As of this writing: Stage 0 (setup),
Stage 1 (scaffold — the API skeleton and the `core` workflow shim) and
Stage 2 (the synthetic data generator — run `python data/sanchay/generate.py`
to produce it) are merged. Stage 3 (intake and the demand profiler) has not
started. Stages 4-6 (forecasting/policy/API) and 7-8 (the web frontend)
have not started either — `web/` does not exist yet.

Each stage's own report lives in `docs/sanchay/stages/STAGE-0N.md` (what was
built, proof numbers, what's still open) and is merged into
`sanchay/integration` via a reviewed PR before the next stage starts.

## Repo layout

```
accelerators/sanchay/wayam_sanchay/   the Sanchay module itself
  analysis.py     data intake, cleaning, pattern labelling (Stage 3)
  models.py       the four forecasters: Steady/Seasonal/Lumpy/New (Stage 4)
  policy.py       safety stock / reorder point / exception formulas (Stage 5)
  planner.py      net need, transfers, Sankalp-priced proposal options (Stage 5)
  workflow.py     weekly_run / nightly_cover_check (Stage 5)
  store.py        sanchay_* table definitions (Stage 3)
  ask.py          Ask Bodham — Q&A over the real figures (Stage 8)
  api.py          the /sanchay FastAPI router (Stage 6)

core/              a thin stand-in for the real wayam_core (see
                   docs/sanchay/CORE_SHIM.md) — the @step decorator, Workflow
                   runner, Ctx (log/needs_you/audit/llm), a hash-chained
                   audit log, and /runs + /audit + /audit/verify.

api/main.py        the FastAPI app — mounts core's and Sanchay's routers.

data/sanchay/      the synthetic data generator (Board 5). Run it to produce
                   depots/vendors/items/item-depot pairs, 36 months of
                   issue/stock/order history, and 12 planted named cases
                   (including a "hero" example used throughout the UI).
                   Generated *.csv files are gitignored — only the generator
                   code is committed.

web/               the Next.js frontend (Stage 7 — not built yet).

tests/sanchay/     unit and contract tests, one file per module.
tests/golden/sanchay/  a pinned replay of a full weekly run (Stage 8).

docs/sanchay/      everything about this rebuild:
  handoff/SPEC.md        the original Developer Handoff, as received
  design/screens/        10 reference UI screens (numbered 00-10)
  design/states/         13 reference UI states (S01-S13)
  PLAN.md                task checklist, every stage
  PROGRESS.md             resume point — read this first if you're picking
                          this project back up
  DECISIONS.md            every decision, conflict and workaround, logged
  CORE_SHIM.md            what the core/ shim offers and how to replace it
  stages/STAGE-0N.md      one report per completed stage

legacy/            everything from this repo before the rebuild (an earlier,
                   different Sanchay build — dark Vakyam-themed frontend,
                   a statsforecast-based backend). Superseded, not deleted;
                   see docs/sanchay/DECISIONS.md for why. Not part of the
                   current build — don't start servers from here.
```

## Running it

Requires Python 3.12+. (Node/npm will also be needed once `web/` exists in
Stage 7 — not yet.)

```bash
# 1. One-time setup
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -e accelerators/sanchay

# 2. Generate the synthetic dataset (deterministic, seed 73; ~1-2 min)
python data/sanchay/generate.py
# writes CSVs + as_of.json into data/sanchay/ (gitignored)

# 3. Run the API
uvicorn api.main:app --port 8020 --reload
# NOTE: port 8000 is already used by an unrelated project on this machine —
# see docs/sanchay/DECISIONS.md. Use 8020 for this project specifically.

# 4. Run the tests
ruff check .
pytest tests/sanchay -q
```

Once running, a few endpoints to sanity-check against:

| Endpoint | What it shows |
|---|---|
| `GET /health` | `{"status": "ok", "modules": ["sanchay"]}` |
| `GET /runs` | Workflow run history (empty until a run is triggered — Stage 6) |
| `GET /audit` | The hash-chained audit trail of every officer decision |
| `GET /audit/verify` | `{"ok": true, ...}` — confirms no audit entry has been tampered with |

The `/sanchay/*` endpoints themselves (snapshot, items, exceptions,
proposals, etc.) are added through Stage 6 — check `docs/sanchay/PLAN.md`
for which ones exist right now.

## If you're picking this up cold

1. Read `docs/sanchay/PROGRESS.md` — it names the exact next task.
2. Read `docs/sanchay/PLAN.md` for the full checklist and where that task
   sits in the bigger picture.
3. Read `docs/sanchay/DECISIONS.md` for anything that might surprise you
   (naming workarounds, calibration choices, the port-8000 conflict, etc.)
   before assuming something is a bug.
4. `docs/sanchay/handoff/SPEC.md` and `docs/sanchay/design/` are the actual
   source of truth for scope and visual design — when in doubt, they win
   over anything else, including this README.

## Contributing / commit discipline

Small, atomic commits (one formula, one endpoint, one component — see
`docs/sanchay/handoff/SPEC.md`'s Section 0.3 for the exact convention), one
branch per stage (`sanchay/stage-0N`, branched from `sanchay/integration`),
merged via PR with `git log` kept intact (no squashing). Never push directly
to `main`.
