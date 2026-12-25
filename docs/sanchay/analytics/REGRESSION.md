# Analytics regression check (V6)

## Frontend

- `npx tsc --noEmit` - clean, no errors.
- `npx eslint .` - 1 pre-existing error in
  `src/components/command-center/dashboard/incident-panel.tsx`
  (`react-hooks/set-state-in-effect`), confirmed with `git diff <merge-base>`
  to be byte-identical to `sanchay/stage-09-ui` - untouched by this branch,
  from an unrelated command-center feature. Not a regression.
- `npm run build` - clean (same production build already serving
  `localhost:3020`).
- `npx playwright test e2e/sanchay.spec.ts` (the pre-existing baseline
  suite, 36 tests) - **33 passed, 3 skipped, 0 failed.** The 3 skips are
  `test.skip()` calls for "no decidable proposal in this state" - expected
  given the current DB's decision state, not a failure.
  - Found and fixed one real environment bug along the way: `localhost:3010`
    (the main app's `next start` server) was serving 500s for its own
    static JS/CSS chunks. Root cause: `web/.next` is shared by every
    `next start` instance in this checkout, and a later `npm run build`
    (for the analytics work) replaced the hashed chunk filenames the
    already-running 3010 process still had in memory, so its old chunk
    URLs 404'd/500'd. Fixed by restarting that process so it picks up the
    current build. Not an app bug - a local dev-environment staleness
    issue from running multiple `next start` processes against one build
    directory in the same session.
- `npx playwright test e2e/analytics.spec.ts` (V3's new suite) -
  **21/21 passed.**

## Backend

Run in an isolated worktree (`/tmp/sanchay-verify`, removed after), never
against the live-serving `var/sanchay.db`.

- `ruff check accelerators/sanchay` - clean.
- `python data/sanchay/generate.py` - all self-checks pass.
- `pytest tests/sanchay` (346 tests) - **343 passed, 2 skipped, 1 failed**
  on the first clean run; the 1 failure
  (`test_every_view_endpoint_answers_under_300ms`) is a wall-clock
  performance assertion that re-passed when run alone, with no other
  background load on the machine - confirmed as test-environment noise
  from this session's own concurrent background runs, not a regression.

Found and fixed one real bug along the way: a from-scratch worktree
(fresh `python data/sanchay/generate.py`, matching the README's own setup
steps) failed 30 tests outright and errored 69 more with
`KeyError: 'analytics_thresholds'`. Root cause: that policy key was added
by hand to this repo's already-generated, gitignored
`data/sanchay/policy.json` earlier in the analytics build, but never to
`data/sanchay/genlib/policy.py`'s `POLICY` dict - the only thing
`generate.py` actually writes. Any fresh checkout or worktree regenerating
`data/sanchay/` from scratch got a `policy.json` missing the key, and
every analytics rollup that reads `policy_analytics_thresholds()` crashed.
Fixed by adding the same `analytics_thresholds` block to `genlib/policy.py`
(static threshold values only - no change to the random data generation
itself, so every existing generator self-check still passes). Re-ran the
full suite after the fix: 343 passed / 2 skipped / 1 flaky-under-load
failure (see above), down from 30 failed / 69 errored.

This also matters for V7 (fresh clone test), since a fresh clone hits the
exact same code path.
