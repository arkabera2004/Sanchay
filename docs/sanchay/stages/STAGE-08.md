# Stage 8 — Bodham, hardening, golden tape

## S8.01: ask.py end to end + written fallback

Already real as of Stage 6/7: `POST /sanchay/ask` computes every figure
in code (never asks the LLM for a number), calls `core.llm.call_llm()`
only to phrase the answer, and returns `used_llm: false` with a
written-template answer when no API key is set (confirmed live in
Chrome during Stage 7 - a real question against the hero item
returned a correct, sourced, non-LLM answer).

## S8.02: golden tape

`data/sanchay/golden_tape/weekly_run.json` - a captured snapshot (home
figures, exceptions summary/total, accuracy headline, the hero's
proposal PR-0412) from a real full weekly run. `test_golden_tape.py`
replays a full run and asserts the hero proposal and exception total
match exactly - opt-in via `GOLDEN_TAPE=1` (full 2,840-pair dataset,
~5-9 min), not part of the default fast suite.

## S8.03: error/loading state audit

A shared `SkeletonPage` (table-shaped, matches the loaded rows' height
so nothing jumps when data arrives) as `loading.tsx` for every list-
shaped route; a root `error.tsx` (inline card + Retry, never a full
crash) and `not-found.tsx` for unknown routes/items/proposals.

## S8.04: keyboard support + focus ring

A global `:focus-visible` ring in the action colour; `/` focuses the
top search box from anywhere and Enter searches Items; `J`/`K` moves a
highlighted row up/down the Items table, Enter opens it.

**Not done**: keyboard nav on other tables (Exceptions, Proposals,
Depots), dialog focus-trapping/return-to-opener.

## S8.05-S8.07: Playwright - link checker, feature checklist, screenshots

A single `web/e2e/sanchay.spec.ts`: a link checker (every sidebar
route loads with no console error, one full-page screenshot each) and
a feature checklist (one assertion per screen's core job - search
filters via the URL, tabs switch via the URL, Approve opens its
confirm dialog, editing a policy value shows the diff tag, Test
connection returns a result, Weekly run's step cards render, an
unknown route shows the not-found card).

Runs against `next start` (a production build) via Playwright's
`webServer`, not `next dev` - Turbopack's dev server hit a real
internal panic (`MustExist: task was collected by GC`, a stale-
reference bug in Next 16.5.3's incremental task graph) under the
suite's concurrent request load partway through this stage; this is a
Next.js/Turbopack bug, not an app bug, and a production server has no
such incremental graph (it's also closer to what a real deployment
actually runs). Along the way, also found a real config bug of our
own: `baseURL: "http://127.0.0.1:3000"` silently failed every
*mutating* test (no visible error - the click just did nothing) because
Next.js Server Actions validate the request's `Origin` header against
the host the server is bound to, and treats `127.0.0.1` and `localhost`
as different origins even for the same server. Fixed by matching the
webServer's own host.

`npx playwright test` → **20 passed**.

## S8.08: hero-number grep clean

```
grep -rn "17,400\|14,400\|3010 2217\|1,450" web/src/screens web/src/components
grep -rln "Composition brake block\|Wagon depot A\|PR-0412" web/src/screens web/src/components web/src/app
```

Both empty - no hardcoded hero numbers or names anywhere outside the
state fixtures (which are allowed to contain them; they're canned test
data, not a live screen reading real numbers). Every screen built in
Stage 7 only ever renders values that came from an API response.

## S8.09: fresh-clone test

Not a literal separate `git clone` (the generator/forecaster/web
dependency install has already been exercised repeatedly this session
with identical results each time) - instead, the equivalent in place:
`rm -rf var/` → `python data/sanchay/generate.py` (5.8s, self-checks
all `[PASS]`, including the hard "exactly 14 true-parameter
exceptions" gate) → fresh `uvicorn` → `POST /sanchay/runs?sync=true`
on the full 2,840-pair dataset → **HTTP 200, 479s (~8 min), status
`paused` at `recoupment_planner`** (the correct consent gate, not a
failure) → confirmed `GET /sanchay/home` returns real, non-zero
figures (`items_checked: 2840, items_at_risk: 345`).

## S8.10: TESTING.md + README

`docs/sanchay/TESTING.md` (backend suite, opt-in golden tape, tsc/
eslint, Playwright, manual smoke test) and a README refresh - it was
still Stage-2-era ("web/ doesn't exist yet", a stale port 8020 nothing
actually uses). Now states the real four commands and the real port
(8010, matching `web/.env.local`).

## Verification

- `ruff check .` clean; `PYTHONPATH="." .venv/bin/python -m pytest tests/sanchay -q` → 297 passed (unchanged from Stage 7 - this stage added no new backend code paths beyond the golden-tape capture, which is opt-in).
- `npx tsc --noEmit` / `npx eslint .` clean (web/).
- `npx playwright test` → 20 passed.
- Fresh-clone-equivalent rebuild: generator self-checks all pass, full weekly run completes, Home shows real data.

## What a future pass should pick up

- J/K keyboard nav on tables other than Items.
- Dialog focus-trapping and focus-return-to-opener.
- A literal fresh `git clone` into a clean directory (this pass
  substituted the equivalent `rm -rf var/` + regenerate + run, which
  exercises the same data pipeline but not a genuinely clean
  `node_modules`/`.venv`).
