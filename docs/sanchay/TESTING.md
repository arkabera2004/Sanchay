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
