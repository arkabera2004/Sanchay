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
build stages, checked off as it lands). As of this writing: Stages 0-7 are
merged — the full backend (data generator, intake/profiler, forecasters,
stock policy/cover/planner, the `/sanchay/*` API) and the full frontend
(`web/`, all 11 screens, all 13 states) both exist and run end to end.
Stage 8 (Bodham hardening, golden tape, Playwright, fresh-clone/doc checks)
is in progress — see `docs/sanchay/stages/STAGE-08.md`.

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

Requires Python 3.12+ and Node 20+. Four commands, backend then frontend:

```bash
# 1. One-time setup
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -e accelerators/sanchay

# 2. Generate the synthetic dataset (deterministic, seed 73; ~6s)
python data/sanchay/generate.py
# writes CSVs + as_of.json/policy.json into data/sanchay/ (CSVs gitignored)

# 3. Run the API, then a full weekly run (~5-9 min on a 4-core laptop)
uvicorn api.main:app --port 8010 --reload
curl -X POST "http://127.0.0.1:8010/sanchay/runs?sync=true" \
  -H "Content-Type: application/json" -H "X-Role: admin" \
  -d '{"workspace": "default", "params": {"data_dir": "'"$(pwd)"'/data/sanchay", "as_of": "2026-12-07"}}'

# 4. Run the frontend
cd web && npm install && npm run dev
# open http://localhost:3000
```

Port 8000 is already used by an unrelated project on this machine (see
`docs/sanchay/DECISIONS.md`) - 8010 is this project's own port, matching
`web/.env.local`'s `NEXT_PUBLIC_SANCHAY_API_BASE`.

To run a second instance on different ports (e.g. verifying a branch
alongside the main dev instance), create `web/.env.local` with
`NEXT_PUBLIC_SANCHAY_API_BASE=http://127.0.0.1:<your-backend-port>`
before `npm run dev`/`npm run build` - the frontend falls back to 8010
otherwise. `uvicorn ... --port <your-backend-port>` is the only other
change needed; everything else in the steps above is unchanged.

One `web/` folder can serve only one frontend port, because
`NEXT_PUBLIC_*` values are baked in at build time - running two
`next start`/`next dev` instances from the same `.next` build (e.g. one
on 3010 pointed at 8010 and another on 3020 pointed at 8020) means
whichever one you rebuild most recently silently breaks the other's
static chunk references. Switch `.env.local` and rebuild before
starting a different port, rather than trying to run both at once from
this one checkout.

## Git hooks

After cloning, run: `git config core.hooksPath .githooks` - enforces
the commit message format (`<type>(<scope>): summary` + a `What:`/
`Why:`/`Verified:`/`Task:` body, under 150 changed lines) and blocks
pushing to `main` or force-pushing any branch.

## Demo

Three one-command scripts, always on 8020 (backend) / 3020 (frontend) -
never 8010/3010, which stay reserved for everyday dev work:

```bash
scripts/demo_reset.sh   # wipe var/, regenerate seed 73, one full weekly
                         # run (no pairs_limit - a capped run leaves the
                         # live data wrong), refresh analytics, verify
                         # the demo's known-good state (2,840 items
                         # checked, the hero proposal pending, every
                         # analytics page non-empty, the audit chain
                         # intact), then stop the backend again
scripts/demo_start.sh    # start the backend, build+start the frontend
                         # if needed, pre-warm every page, print the URLs
scripts/demo_stop.sh     # stop only 8020/3020
```

Run `demo_reset.sh` once before a demo (or whenever the data looks
wrong), then `demo_start.sh` right before walking in. See
`docs/sanchay/demo/` for the full readiness report and its evidence.

## Analytics (A1-A6)

Six read-only reporting pages at `/analytics/inventory`,
`/analytics/abc-ved`, `/analytics/consumption`, `/analytics/vendors`,
`/analytics/orders` and `/analytics/impact`, backed by
`GET /sanchay/analytics/{page}` (plus `.../export` for CSV) and a
scheduled rollup that runs automatically right after every weekly run -
no extra setup step beyond "Running it" above. See
`docs/sanchay/analytics/DESIGN.md` for what each page shows and
`docs/sanchay/TESTING.md`'s Analytics section for how to verify it.

See `docs/sanchay/TESTING.md` for how to run the backend/frontend test
suites, the golden-tape replay, and the Playwright e2e suite.

Once running, a few endpoints to sanity-check against:

| Endpoint | What it shows |
|---|---|
| `GET /health` | `{"status": "ok", "modules": ["sanchay"]}` |
| `GET /runs` | Workflow run history |
| `GET /audit` | The hash-chained audit trail of every officer decision |
| `GET /audit/verify` | `{"ok": true, ...}` — confirms no audit entry has been tampered with |
| `GET /sanchay/home` | The Monday brief's four figures and decide-first list |
| `GET /docs` | Full OpenAPI listing of every `/sanchay/*` route |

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
