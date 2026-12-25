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
