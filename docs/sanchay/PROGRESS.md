# Progress / resume point

**Stage 8 (Bodham hardening, golden tape) is done on `sanchay/stage-08`
and pushed - all 10 items (S8.01-S8.10). The whole Sanchay build
(Stages 0-8) is now complete and verified end to end: a real golden-
tape snapshot + opt-in replay test, error/loading states and a visible
focus ring on every screen, `/` and `J`/`K` keyboard nav, a 20-test
Playwright suite (link checker + feature checklist + screenshots) run
against a production build, a clean hero-number grep, a fresh-clone-
equivalent rebuild (full weekly run: HTTP 200, 479s), and TESTING.md +
a refreshed README. See STAGE-08.md for the two real bugs this pass
found (a Turbopack dev-server internal panic under concurrent test
load, worked around by testing against `next start` instead of `next
dev`; a Server Actions Origin-header mismatch between `127.0.0.1` and
`localhost` that silently failed every mutating Playwright test).
Next: open/merge the PR into `sanchay/integration` - Stages 0-8 are
all that this project's own PLAN.md defines, so that merge closes out
the whole build.

Stage 7 (the frontend, Board 2) was done on `sanchay/stage-07`, merged
via PR #17 - all 11 screens, all 13 states, design tokens, and the
server-action mutation layer, built and verified interactively in
Chrome against a real full weekly run. See STAGE-07.md for the full
list of real bugs that pass found and fixed (several in already-
merged Stage 6 backend code, not just the new frontend) and the
logged scope cuts (native Select/Checkbox/Radio instead of custom
components, no lakh/crore money formatting).

Stage 5S and Stage 6 (API views, S6.01-S6.21) were done on
`sanchay/stage-06`, merged via PR #15. All 21 Board 3 endpoints exist,
rights/fixture-mode/performance gates are met, and two real contract
gaps found while closing out Stage 6 were fixed: `GET /sanchay/home`'s
12-week accuracy figure, and the New-pattern similar-item block on
`GET /sanchay/items/{pl}/{depot}` (see CONTRACT-GAPS.md). See
STAGE-06.md for full evidence.**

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
- 2026-12-19 (cont.): Finished S4R.15-19. Steady: confirmed AICc
  already picks damped-trend ETS correctly (no change needed).
  Lumpy: `choose_method()` backtests Croston-SBC vs TSB on 3-month
  totals, winner-takes-pair, both WAPE scores stored. Steady and
  Lumpy: ranges swapped to split-conformal (confidence.py's new
  `backtest_residuals`/`split_conformal_range`), replacing ETSModel's
  Gaussian interval and the lognormal approximation respectively. New:
  Board 4's weighted same-depot similarity (wagon_use 0.4 + family 0.3
  + vendor_group 0.15 + TF-IDF 0.15), scaled by first-real-month ratio
  - "fleet" interpreted as family, logged in DECISIONS.md. Confidence
  bands: removed the 2-origin shortcut (full 12-origin everywhere now),
  corrected thresholds to 80%/60%. 5 commits, pushed; `pytest
  tests/sanchay -q` -> 152 passed; `ruff check .` clean. Re-measured
  (same 160-pair sample, "after-all"): Steady/Lumpy pooled accuracy
  essentially unchanged (0.787/0.206), Seasonal 0.746 (up from 0.703).
  Range coverage: Lumpy 24.4% -> 70.0% (a real fix), **Steady 76.7% ->
  51.3% (a real regression from the same split-conformal swap)** -
  logged honestly in DECISIONS.md, not reverted or hidden. See
  STAGE-04.md's "After-all" table.
- 2026-12-19 (cont.): Built S4R.03 - generate.py now persists each
  pair's PatternParams to `groundtruth_pattern_params.csv` (eval-only;
  added a `new_ratio` field for New pairs, previously discarded).
  `eval/ceiling.py` computes each pair's noise-free expected demand
  from the Board 5 formula and scores it like a real model: full
  2,840-pair ceiling accuracy - Steady 79.9%, Seasonal 79.8%, Lumpy
  19.1%, New 79.4% (n=45, the only pairs clearing >= 3 real months),
  overall 79.3%. Applied S4R.23's decision rule per pattern (see
  DECISIONS.md): Steady accepted (within 3 points of ceiling), Seasonal
  left open as a real 5.2-point gap (but note the ceiling itself is
  below Board 4's 87% target - unreachable either way), Lumpy accepted
  with a caveat (model and ceiling both land far below 72%, confirming
  the target itself isn't reachable), New left unmeasured (every
  160-pair sample this session drew zero New pairs with enough real
  history - needs a `--full` or re-seeded run). 2 commits, pushed;
  `pytest tests/sanchay -q` green; `ruff check .` clean.
- 2026-12-19 (cont.): S4R.24 - updated PR #11's description with the
  full set of tables (measurement fix, Seasonal/Lumpy/Steady/New
  rework, ceiling, decisions per pattern), merged into
  `sanchay/integration` (`gh pr merge 11 --merge`), branched
  `sanchay/stage-05` from the updated integration branch and pushed.
  Stage 4R is done: 24 commits total across S4R.01-S4R.24 this session
  (not counting the Stage 4 first pass's original 18). `pytest
  tests/sanchay -q` -> 161 passed on `sanchay/integration` before the
  branch cut.
- Next: Stage 5 (Board 3 · the policy/cover/planner formulas) - S5.01
  `daily_rate` through S5.09 `transfer_qty`, one formula per commit
  with a hand-worked test each, then S5.10's exception count (must be
  exactly 14 under the default policy), S5.11 Purti lead-time stats,
  S5.12 Sankalp's 3 proposal options, S5.14-16 the workflow steps and
  decide/undo/comment actions, ending with PR-0412 (the hero's
  transfer-plus-demand proposal) as the "done when" proof. Stage 6
  (API) remains entirely unstarted after that - per the scale note
  below, this is still a multi-session build.
- 2026-12-19 (cont.): Stage 5 built and merged (PR #12) on the belief
  that no board images existed - real images then arrived
  (`docs/sanchay/handoff/board-0N-*.png`), superseding the earlier
  text-reproduction SPEC.md was built from. Started S5R (fix Stage 5
  against the real boards) on `sanchay/stage-05r`. S5R.00: committed
  all six boards, repointed SPEC.md, logged every build-vs-board
  difference in DECISIONS.md (cover_monitor is a real separate step,
  Purti keyed by vendor not vendor_group, the generator needs its own
  true-parameter exception check, the hero's planted donor is WD-D not
  whatever the full run picked, transfer_qty rounds down/demand_qty up,
  Sankalp's "demand only" must price the full net_need). S5R.01: built
  `genlib/true_exceptions.py` - computes exceptions from the
  generator's own TRUE demand rate and TRUE vendor lead time (never
  through Sanchay), and calibrates `imms_stock_today.csv` so exactly
  14 pairs trip it (3 under 30 days / 5 safety / 4 transfer possible /
  2 low confidence), enforced as a hard failure in `generate.py`. Took
  several iterations to get right - the real structural finding: many
  long-lead-time/high-safety-stock items' own reorder point already
  implies more than 120 days of cover, so "no real donor anywhere" and
  "safety-only" categories aren't freely choosable from any item, only
  ones whose reorder point stays under ~110 days everywhere they're
  stocked. 1 commit (379 lines - logged as a deliberate exception to
  the 150-line guideline, the calibration and its own verification
  function are too tightly coupled to split), pushed; full suite ->
  226 passed; `ruff check .` clean.
- S5R.02: fixed `purti.py` to key by the pair's latest-PO vendor +
  family (tier 1), falling back to vendor_group+family (tier 2), then
  a fixed figure (tier 3). Re-ran the full pipeline: 373 -> 295
  exceptions. Explained the remaining 295-vs-14 gap with a hero-based
  table in STAGE-05.md - the hero's own forecast rate is ~25% low
  against the true rate, large enough on its own to flip `is_exception`
  from True to False for that pair, foreshadowing S5R.06.
- S5R.03: diagnosed why the full run's donor isn't the board-planted
  WD-D. Not a bug - `surplus_at_donor` requires both `cover > 120`
  days and `on_hand > reorder_point + 30 days of rate`; WD-D clears
  the first but fails the second (its own high `sd_daily` pushes its
  reorder point above its on_hand). Among the real donors (WD-E,
  WD-G, WD-K), WD-G has the largest surplus and wins
  `recoupment_planner`'s `max()` tie-break. Logged in STAGE-05.md and
  DECISIONS.md; `DONOR_PAIRS`' WD-D planting left unchanged (fixing it
  is a generator-planting change, out of S5R's scope).
- S5R.04: `transfer_qty` now rounds down to pack size (`math.floor`);
  Sankalp's "transfer + demand" `cost_now` now includes
  `estimate_transfer_cost` (5% of transfer value) on top of the
  remaining demand cost; confirmed "demand only" already sized to the
  full `net_need`. Hand-worked hero test: transfer+demand = Rs
  211,050, demand only = Rs 402,000.
- S5R.05: split `cover_monitor` back out as its own step, per Board
  3's 6-step chain. `stock_policy` now only persists the numbers
  (daily_rate, lead time, `late_share`, safety_stock, reorder_point,
  aac_proposed); the new `cover_monitor` step computes days_of_cover,
  dues_on_time, is_exception, exception_tags, surplus_at_donor from
  those plus stock_today/orders. `weekly_run` is now the full 6-step
  chain; `nightly_cover_check` = `[data_intake, cover_monitor,
  recoupment_planner]`. Full suite: 234 passed.
- Next: S5R.06 - feed the detected level shift (+21% six weeks back)
  into the hero's forecast; report forecast and days of cover before
  vs. after. Then S5R.07 (fix Steady's split-conformal range coverage,
  51% -> target 78-84%), S5R.08 (delete var/, full weekly_run, record
  exceptions/PR-0412/run time in STAGE-05.md, open and merge PR
  `sanchay/stage-05r` -> `sanchay/integration`, continue to Stage 6).
  S5R.09 (switch the generator to pure Poisson) is conditional on the
  user adding "GENERATOR: POISSON APPROVED" and was not triggered
  this round.
- S5R.06: `forecaster` now reads `sanchay_profile`'s
  `level_shift_detected`/`level_shift_pct` per pair and scales that
  pair's q10/q50/q90 by `(1 + level_shift_pct)` before persisting -
  the detected shift feeds the forecast instead of sitting unused.
  Hero: forecast 1,110/mo -> 1,338/mo (Board 1 wants ~1,450), days of
  cover 22.2 -> 18.4, `is_exception` False -> True, now agreeing with
  the true-parameter oracle. Full suite: 234 passed.
- S5R.07: found and fixed two real bugs in `confidence.py`'s
  split-conformal range, not a tuning change - (1) naive
  linearly-interpolated percentiles instead of the finite-sample-
  corrected rank `conformal_margin` (same file) already used, (2)
  `SPLIT_CONFORMAL_MIN_TRAIN` (24) starving the earliest outer-backtest
  origins' inner calibration call down to 0-11 residuals instead of
  12, lowered to 12. Re-measured (160-pair sample): Steady 51.3% ->
  77.0% (back to its pre-regression 76.7%), Lumpy 70.0% -> 88.7%,
  Seasonal 55.1%/62.2% -> 72.7%, against Board 4's 78-84% target.
  Steady now within 1 point of the band; Lumpy/Seasonal left as
  honest side effects, not tuned further. Full suite: 234 passed.
- S5R.08: deleted `var/`, ran the full 6-step `weekly_run` on all
  2,840 pairs (17.0 minutes, mostly `forecaster`'s model fitting).
  Ended `paused` (the correct, designed state - `recoupment_planner`
  pauses for a stores officer's `needs_you` consent after drafting
  every proposal, same gate the deleted 373 decisions had been
  through). 345 exceptions (not comparable to the oracle's 14 - that
  checks the generator against itself, not Sanchay's pipeline against
  2,840 pairs of real noise); breakdown by tag in STAGE-05.md. Hero's
  PR-0412: transfer 300 from WD-G, demand_qty 0 (net_need 316.6 is
  below policy's 10%-of-AAC "worth raising" floor once the transfer
  covers it - a different, legitimate case from S5R.04's own
  hand-worked illustrative test, not a regression - explained in
  STAGE-05.md). This closes S5R - next: open and merge PR
  `sanchay/stage-05r` -> `sanchay/integration`, then continue to
  Stage 6.
- 2026-12-20: Resumed on `sanchay/stage-06`. Found S6.01-S6.18 already
  committed (10 commits) from a prior pass this branch's history
  doesn't narrate in this file - PROGRESS.md/PLAN.md were stale,
  git log was ground truth. Committed the already-drafted,
  already-tested S6.19 (core passthrough confirmation),
  S6.20 (performance: cached IREPS vendor lookup, paginate-before-
  sparkline on `GET /sanchay/items`, `sources` row counts from
  `extract_status.json` only - full suite 294 passed), and S6.21
  (number-format decision logged). Closed two real CONTRACT-GAPS.md
  gaps found while reviewing: `GET /sanchay/home`'s 12-week accuracy
  figure (now calls `get_accuracy(weeks=12)`, which only reads
  already-persisted `sanchay_backtest` rows) and the New-pattern
  similar-item block on `GET /sanchay/items/{pl}/{depot}` (turned out
  cheap - `forecast_new()` already stored its analog's
  `(key, similarity)` in `sanchay_demand_stats.drivers_json`, just
  needed reading). Folded the orphaned 601-pair accuracy re-
  verification into STAGE-04.md and discarded the 4 scratch files.
  Next: PLAN.md's Part A final gate (rebuild-from-zero + timing
  verification), then PR `sanchay/stage-06` -> `sanchay/integration`.

- 2026-12-21: Built Stage 7 (the frontend) on `sanchay/stage-07`, cut
  from `sanchay/integration` after Stage 6's PR #15 merged. 24
  commits: scaffold, design tokens, server-action mutation layer, all
  11 screens, all 13 states. Unlike prior stages, verified mostly by
  clicking through the real app in Chrome against a live full weekly
  run rather than relying on `tsc`/`eslint` alone - found and fixed
  ~11 real bugs this way, two of them in already-merged Stage 6
  backend code (proposal status literal mismatch, multi-word search
  broken by space-stripping). Full list and before/after evidence in
  STAGE-07.md. `pytest tests/sanchay -q` -> 297 passed (3 new backend
  regression tests from the gaps found); `ruff check .` and
  `npx tsc --noEmit`/`npx eslint .` all clean. Logged scope cuts:
  native Select/Checkbox/Radio/Toast instead of Board 2's custom
  components, no lakh/crore money formatting, no keyboard shortcuts,
  Weekly run has no true live polling (core has no async runner).
  Next: open and merge PR `sanchay/stage-07` -> `sanchay/integration`,
  then Stage 8 (Bodham hardening, golden tape) is a separate session.
- 2026-12-21 (cont.): Built Stage 8 on `sanchay/stage-08`, cut from
  `sanchay/integration` after PR #17 merged. S8.01 (ask.py) was
  already real from Stage 7, confirmed not rebuilt. S8.02: captured
  data/sanchay/golden_tape/weekly_run.json from a real run; opt-in
  (GOLDEN_TAPE=1) replay test asserts the hero proposal and exception
  total byte-for-byte. S8.03: SkeletonPage loading.tsx on every list
  route, a root error.tsx/not-found.tsx. S8.04: global focus-visible
  ring, "/" focuses search, J/K + Enter navigate the Items table.
  S8.05-07: a 20-test Playwright suite (link checker + feature
  checklist + screenshots) - found Turbopack's dev server has a real
  internal panic under the suite's concurrent load ("MustExist: task
  was collected by GC", a Next 16.5.3 bug, not ours), worked around by
  testing against `next start` instead of `next dev`; also found our
  own bug, a baseURL mismatch (127.0.0.1 vs localhost - two different
  origins to Next's Server Actions) that silently failed every
  mutating test with no visible error. S8.08: hero-number grep clean
  (no changes needed - already true from how Stage 7 was built).
  S8.09: rm -rf var/ + regenerate + full run as the fresh-clone
  equivalent - HTTP 200, 479s (~8 min), Home returns real data.
  S8.10: TESTING.md + a README refresh (it was still Stage-2-era).
  `pytest tests/sanchay -q` -> 297 passed (unchanged - no new non-
  opt-in backend paths); `ruff check .`/`tsc --noEmit`/`eslint .`
  clean. This closes Stage 8 - PLAN.md's full 8-stage checklist is
  now done. Next: open and merge PR `sanchay/stage-08` ->
  `sanchay/integration`.

## Stage 09 P1: design-system token foundation (light) - done

Added tier-1 raw palette (`--ref-*`) feeding the existing tier-2
`--color-*` semantic tokens in `web/src/app/globals.css`; added
`ts-title`/`ts-section`/`ts-body`/`ts-small`/`ts-table-header` Tailwind
v4 `@utility` classes for the Inter Tight type scale; migrated all 33
Sanchay screens/components off arbitrary `text-[Npx]` values onto the
new classes; applied `tabular-nums` globally via the body rule. Grep for
hex colors and the 5 arbitrary type-scale bracket patterns under
`web/src/` (excl. `command-center/`, which stays dark/out of scope)
returns zero. `npx tsc --noEmit`, `npm run build` both clean; pre-
existing `command-center/incident-panel.tsx` eslint error is unrelated
to this phase (not touched). REQUIREMENTS.md rows R-SD-03.01/03.02,
R-SD-04.01, R-SD-general.01 flipped to done. PR `sanchay/stage-09-p1` ->
`sanchay/stage-09-final`, merged. Next: Phase P2 (icon registry, logo,
brand).

## Stage 09 P2: icons, logo, brand - mostly done

Built `web/src/components/ui/icons.tsx` (central registry + `AppIcon`),
`IconButton` (forced aria-label + tooltip), and `brand/Logo.tsx` (orange
tile + wordmark). Wired icons into Sidebar nav, top bar (bell, Ask
Bodham), Data sources cards (iMMS/UDM/IREPS colour tiles), and all 6
Weekly run agent step cards. Added `app/icon.svg` favicon. Paper's
original assets were unreachable (`paper-desktop` MCP connection
failed) so icons are Font Awesome equivalents, not crops - logged in
DECISIONS.md with the swap point if Paper reconnects later. Remaining:
full aria-label audit of pre-existing icon-only controls (P2.6, moved to
P8) and a Settings link on the Linked tools row (corrected from an
over-claimed "done" in the P0 ledger, now P4). `npx tsc --noEmit` and
`npm run build` clean throughout. PR `sanchay/stage-09-p2` ->
`sanchay/stage-09-final`, merged. Next: Phase P3 (shell pixel-match).

## Stage 09 P3: shell pixel-match - done

Screenshotted the live Home screen at 1440x900 and compared directly
against `ref/00 Shell template`. Found and fixed: "Stores" tag forced
uppercase by a reused type-scale class, Exceptions count not amber,
Weekly run missing its "Mon" schedule badge, nav counts missing
thousands separators, the Data-is-current card using a single-line
"Label: value" format instead of ref's two-column layout, and - the
biggest one - the search box and the top-bar breadcrumb were swapped
(search sat in the top bar; no breadcrumb existed at all). All six
fixed. Added `Breadcrumb` (client component, matches pathname to the
active nav item). `npx tsc --noEmit` clean throughout;
`npx playwright test` 20/20 pass after the restructure. Saved the
before-fix ref/ours pair and a diff table to
`docs/sanchay/reference/compare/`. REQUIREMENTS.md: all six R-UI-00.*
rows now done (two format-only items - "Last extract" display string
and full icon-art fidelity - stay logged as P8/already-logged gaps,
not blocking "done"). PR `sanchay/stage-09-p3` -> `sanchay/stage-09-
final`, merged. Next: Phase P4 (screens 01-10 + Proposals + Audit log).

## Stage 09 P4: screens 01-10 + Proposals list + Audit log - done

Screenshotted every screen at 1440x900 and compared against its `ref/`
image. Found and fixed two real bugs along the way (not just styling):
(1) "Run now" crashed every real run instantly - `POST /sanchay/runs`
never defaulted `data_dir`/`as_of`, so `data_intake()` failed with a
missing-arguments error on literally every click; fixed, plus wired
the previously-dead "Retry from {step}" button end to end (new
`RunCreateRequest.run_id`). Verified against a real end-to-end run
(`5705c18b-...`) that completed all 6 agent steps and paused correctly
for consent. (2) Item detail's "What drives this forecast" bars showed
6290%/914%/2796% instead of 63%/9%/28% - the stored `drivers_json` was
already correct (confirmed by reading `var/sanchay.db` directly), the
screen was just multiplying an already-normalized percentage by 100
again; also added the Season/Fleet holdings/Overhaul schedule display
labels. Separately fixed a consistent depot-code-vs-name gap across
Exceptions/Items/Item detail/Proposal review/Proposals list/Depots/
Forecast accuracy (all showed raw "WD-X" where `ref/` shows "Wagon
depot X") via a small `depotName()` helper. Logged two items for later
phases rather than guessing: a ~19x cost-magnitude gap between two
Sankalp-priced options on a real proposal (Phase P7 territory) and
"Use last week's forecast" having no backend support at all (now in
CONTRACT-GAPS.md). `npx tsc --noEmit`, `npx eslint .` (pre-existing
unrelated `command-center` error only), `npm run build`, and
`npx playwright test` (20/20) all clean throughout. PR
`sanchay/stage-09-p4` -> `sanchay/stage-09-final`, merged. Next: Phase
P5 (the 13 states).

## Stage 09 P9: UI visual-completeness pass - done (this session)

Re-checked every screen (00-10, Proposals list, Audit log) and every
state (S01-S13) against `ref/` on branch `sanchay/stage-09-ui`, fixing
real bugs found along the way rather than just cosmetic drift: sidebar
nav counts were only ever wired up on Home (every other screen's
sidebar silently showed blank counts); AAC was wrongly formatted as
money with a "Rs" prefix sitewide (it's a unit count); Items' table was
missing its Forecast-a-month and Safety-stock columns entirely; the
first exception row wasn't tinted/highlighted; depot cards used the
wrong (red, not amber) tone and an invisible tint; the accuracy-by-week
chart had no axis labels at all; a demand-pattern diff column could
render the literal string "+-0"; the Ask Bodham panel dumped raw
backend field names and 14-decimal floats instead of a "What it means"
box, had no question bubble, and the input sat at the top instead of
the bottom; the S09/S11 proposal dialogs never actually opened from
their `?state=` URLs (and the S11 fixture itself was wrong - a
post-rejection shape instead of the pending pre-decision one); S10 was
missing the decision note, the audit-log caption, and showed its toast
as an inline card instead of ref's fixed bottom-right pill; S12 was
missing the entire disabled "Decision" card; weekly-run step cards and
the live log had the same raw-dict-dump bug as Bodham. Logged four real
gaps rather than faking them (see `CONTRACT-GAPS.md`): Weekly run's
"Previous runs" table has no per-run exception count; Stock policy's
review-cadence column isn't a real editable field; the proposal
Timeline is missing shortage-detected/options-priced timestamps; S12's
sidebar can't show a different officer's identity. `npx tsc --noEmit`,
`npx eslint .` (same one pre-existing unrelated `command-center`
error), `npm run build`, and `npx playwright test` (33 passed, 3
skipped - data-dependent, pre-existing) all clean. PR
`sanchay/stage-09-ui` -> `sanchay/stage-09-final`, opened but **not
merged** - this pass covered every screen/state at least once but
didn't reach the "zero open rows, re-verified" bar the original task
spec asked for on every row (09/10/proposals-list/audit-log/S02 got a
lighter pass than 00-08/S05-S13); merge once reviewed. Next: Phase P7
(numbers reconciliation - several flagged accuracy/cost-magnitude
figures), Phase P9 end-to-end, Phase P10 docs, then the final PR to
`sanchay/integration`.

## Known scale note

This spec explicitly expects "hundreds or thousands of commits" across 8
stages (real ML models meeting specific accuracy targets, a ~1.2M-row
synthetic data generator, a full new API, a pixel-matched frontend with 10
screens x 13 states). It will not complete in one sitting. Each stage ends
with its own `docs/sanchay/stages/STAGE-0N.md` report and a PR — treat each
stage's merge as a safe checkpoint to resume from.
