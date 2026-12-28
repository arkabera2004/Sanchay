# Testing Sanchay

## Backend (`accelerators/sanchay/`, `core/`, `api/`)

```bash
.venv/bin/python -m ruff check .
PYTHONPATH="." .venv/bin/python -m pytest tests/sanchay -q
```

~297 tests, a few minutes (most of it is the full-dataset performance
test in `test_api_performance.py`, which runs one real weekly run).

### Golden tape (opt-in, full dataset, ~5-9 min)

```bash
GOLDEN_TAPE=1 PYTHONPATH="." .venv/bin/python -m pytest tests/sanchay/test_golden_tape.py -q
```

Replays a full weekly run and checks it reproduces
`data/sanchay/golden_tape/weekly_run.json` byte-for-byte (seed 73 is
deterministic) - the hero's proposal and the total exception count.
Not part of the default suite since it needs the full 2,840-pair
dataset.

## Frontend (`web/`)

```bash
cd web
npx tsc --noEmit
npx eslint .
```

### Playwright e2e (link checker, feature checklist, screenshots)

```bash
cd web
npm run build          # Playwright's webServer runs `next start`, not
                        # `next dev` - Turbopack's dev server has a
                        # known internal panic under concurrent test
                        # load (S8.05); a production build doesn't hit it.
npm run test:e2e
```

Needs the backend running with a real weekly run already loaded
(`GET /sanchay/home` returning real counts, not zeros) - the feature
checklist exercises real data (a pending proposal, a real search
match, etc).

## Manual smoke test

1. `rm -rf var/`, regenerate (`python data/sanchay/generate.py`),
   start the API, `POST /sanchay/runs?sync=true` - confirms a cold
   start works end to end.
2. Open `http://localhost:3000`, click through the sidebar, open an
   item, open a proposal and Approve it, Undo it.
3. `GET /audit/verify` should still read `{"ok": true, ...}` after the
   above - every officer action writes a hash-chained audit event.

## Analytics (A1-A6, `docs/sanchay/analytics/`)

```bash
# backend
PYTHONPATH="." .venv/bin/python -m pytest tests/sanchay/test_analytics_rollup.py tests/sanchay/test_api_analytics.py -q

# independent verification scripts (CSV/pandas, no new deps) - backend
# must be running on :8020 (or pass a different API base inline)
.venv/bin/python scripts/analytics_sanity.py        # F0.1
.venv/bin/python scripts/analytics_crosscheck.py     # V1 - CSV vs API vs screen
.venv/bin/python scripts/analytics_filtercheck.py    # V2 - filters actually filter
.venv/bin/python scripts/analytics_rightscheck.py    # V4 - depot officer rights
.venv/bin/python scripts/analytics_perfcheck.py      # V5 - p95 < 300ms

# frontend e2e
cd web && npm run build && BASE_URL=http://localhost:3020 npx playwright test e2e/analytics.spec.ts
node web/scripts/analytics_pageload.mjs              # V5 - page load < 2s
```

Manual checklist, one row per page - for each, confirm the stat cards
show non-zero real numbers, Depot/Family/Criticality/Period filters
each change the figures shown, and Export CSV downloads a non-empty
file:

| Page | URL | Extra check |
|---|---|---|
| Inventory health | `/analytics/inventory` | surplus/non-moving tables have rows |
| ABC-VED analysis | `/analytics/abc-ved` | clicking a heatmap cell filters the items table |
| Consumption trends | `/analytics/consumption` | movers table has both up and down entries |
| Vendor performance | `/analytics/vendors` | scorecard sorts by on-time % |
| Orders and dues | `/analytics/orders` | ageing buckets sum to the open-orders count |
| Decisions and impact | `/analytics/impact` | "Sanchay says buy more" renders in neutral, not red/fail, tone |

See `docs/sanchay/analytics/REPORT.md` for what was built and
`CROSSCHECK.md` / `FILTERCHECK.md` / `RIGHTSCHECK.md` / `PERFCHECK.md` /
`REGRESSION.md` / `FRESHCLONE.md` for this build's own verification
results.

## D9 (demo-readiness pass, 2026-12-28)

All of the following are green as of this session, on commit
`63df702` (`sanchay/demo-ready`):

- `ruff check .` - 0 errors.
- `pytest tests/sanchay` (run in an isolated `/tmp` git worktree, with
  `data/sanchay/generate.py` run first since generated CSVs are
  gitignored) - 367 passed, 3 skipped, 0 failed.
- `npx tsc --noEmit` (in `web/`) - 0 errors.
- `npx eslint .` (in `web/`) - 0/0.
- `npm run build` (in `web/`) - succeeds.
- Full `npx playwright test` suite against the live 3020/8020 servers -
  67 passed, 2 skipped, 0 failed (tagged `checkpoint/demo-d4`). The 2
  skips are `test.skip()`s for "no decidable pending proposal at
  WD-A" - the WD-A pending-proposal pool was temporarily thinned by
  this session's own repeated Approve/Reject test runs, not a bug.
  `scripts/demo_reset.sh` restores a full pending set from scratch.

Fresh-clone check: `scripts/demo_reset.sh`/`demo_start.sh` hardcode
ports 8020/3020 (not overridable via env var), so a true side-by-side
run on 8030/3030 wasn't possible without changing those scripts. Did
the next best thing instead: stopped the main checkout's servers,
cloned `sanchay/demo-ready` at its current HEAD into a scratch
directory, built a fresh venv + `npm install`, pointed its own
`web/.env.local` at `:8020`, and ran that clone's own
`demo_reset.sh`/`demo_start.sh` on the (now-free) 8020/3020 - a real
run of the actual deployment artifact, just not concurrently
alongside the main checkout. See the session's commit for the exact
result; the main checkout's demo was restarted afterward.
