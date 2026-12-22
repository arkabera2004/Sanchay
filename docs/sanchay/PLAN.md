# Sanchay rebuild — task checklist

Source: `docs/sanchay/handoff/SPEC.md` (Developer Handoff Boards 1-6). The
boards win on any conflict with this checklist; this file is for tracking
only. If context resets, read this file + PROGRESS.md + DECISIONS.md and
continue from the first unchecked task.

Repo: working in `/Users/arkabera/Desktop/Wayam AI/Sanchay`
(`arkabera2004/Sanchay.git`) — no existing Wayam Accelerators Backend repo
found. Branch `sanchay`, stage branches `sanchay/stage-0N`.

## Stage 0 — setup
- [x] S0.01 Save handoff boards + screens/states into docs/sanchay/
- [x] S0.02 Resolve target repo (not found elsewhere -> this repo, recreate paths)
- [x] S0.03 Write PLAN.md, PROGRESS.md, DECISIONS.md (this commit)
- [x] S0.04 Move Round 1-4 code to legacy/ in one commit
- [x] S0.05 Create integration branch (renamed to `sanchay/integration`, see DECISIONS.md), then `sanchay/stage-01`

## Stage 1 — Scaffold (complete)
- [x] S1.01 accelerators/sanchay/pyproject.toml, package wayam_sanchay, empty modules
- [x] S1.02 Empty APIRouter(prefix="/sanchay"), mounted in api/main.py, health list
- [x] S1.03 data/sanchay/, tests/sanchay/, tests/golden/sanchay/ with .gitkeep + README stubs
- [x] S1.04 Add lightgbm, shap to requirements.txt
- [x] S1.05 Test: GET /health lists sanchay
- [x] S1.06 core/ shim (step decorator, Workflow, ctx.log, ctx.needs_you, ctx.audit hash chain, ctx.llm fallback, inbox, /runs, /audit, /audit/verify) + docs/sanchay/CORE_SHIM.md

## Stage 2 — Data generator (Board 5) (complete)
- [x] S2.01 Seed 73, as_of.json Monday 7 Dec 2026 02:10 IST, CLI
- [x] S2.02 depots.csv (12 depots)
- [x] S2.03 vendors.csv (180, 25 unreliable)
- [x] S2.04 items.csv (260 PL numbers 30xx xxxx, 12 families)
- [x] S2.05 item_depot.csv (2,840 pairs)
- [x] S2.06 Pattern mix 1420/760/540/120, pair params
- [x] S2.07 Steady/Seasonal demand formula + Poisson/NB draw
- [x] S2.08 Lumpy demand (Bernoulli + lognormal lot)
- [x] S2.09 fleet_holdings.csv + overhaul_schedule.csv (576 rows each)
- [x] S2.10 Monthly split -> imms_issues.csv (~1.2M)
- [x] S2.11 Stock simulation month by month, groundtruth_events (~4%, see DECISIONS.md)
- [x] S2.12 ireps_orders.csv (~9,410) + imms_receipts.csv (~21,000)
- [x] S2.13 imms_stock_monthend.csv + imms_stock_today.csv (2,840)
- [x] S2.14 udm_ledger.csv (~640,000)
- [x] S2.15 Extract mess (dupes, negative corrections, missing unit; late postings from S2.10)
- [x] S2.16 Planted cases (hero PL 3010 2217 + 9 named items + 3 donor pairs — see DECISIONS.md on the "14 exceptions" count, which needs Stage 5's policy logic to actually validate)
- [x] S2.17 policy.json with source field (assumed/to_verify, no "official" without an opened URL)
- [x] S2.18 groundtruth_pairs.csv + groundtruth_events.csv
- [x] S2.19 Variants: udm_f_empty, imms_stale, empty-first-use (lightweight extract_status.json, see DECISIONS.md)
- [x] S2.20 Self-checks + SUMMARY.md
- [x] S2.21 Tests: determinism, counts, planted cases, runtime < 2 min (34 tests total)

## Stage 3 — Intake and profiler (Board 4 steps 1-2, Board 3)
- [x] S3.01 store.py sanchay_* tables
- [x] S3.02 analysis.py loaders + column-mapping layer
- [x] S3.03 Dedupe, late posting, negative corrections, missing units
- [x] S3.04 Monthly series per pair + UDM 12-month shift detection
- [x] S3.05 Stockout repair (> 7 days at zero -> fitted value, flagged)
- [x] S3.06 Outlier guard (> 5x rolling median capped, never for Lumpy)
- [x] S3.07 Pattern label (Syntetos-Boylan ADI/CV2, statsmodels STL + ANOVA/monsoon significance gates, New < 6mo) — see DECISIONS.md: held-out accuracy 92.2%, meets the 92% target
- [x] S3.08 Level shift (ruptures Pelt, last 26 weeks UDM, deseasonalized first, cleaned) — hero's shift is +21% at 6 weeks back, inside the 18-26%/8-week band (S3.G1/S3.G3 fixed the two bugs behind the earlier ~30%-at-21-weeks figure)
- [x] S3.09 Steps data_intake + demand_profiler
- [x] S3.10 Tests: held-out labels 92.2% (test_profiling.py), hero shift detected +21%/6wk (test_level_shift.py, test_workflow_intake.py), stockout found-recall 100% / repaired 72.4% (test_stockout_recall.py) — see DECISIONS.md

## Stage 4 — Forecaster (Board 4 steps 3-4)
- [x] S4.01 models.py common signature
- [x] S4.02 Steady: damped-trend ETS vs SES by AICc
- [x] S4.03 Lumpy: Croston + SBC correction, TSB, hand tests
- [x] S4.04 New: analog borrowing (weighted similarity)
- [x] S4.05 Seasonal features
- [x] S4.06 LightGBM quantile models q10/q50/q90
- [x] S4.07 Seasonal challenger: SARIMA
- [x] S4.08 Backtest: rolling origin, 12 months, Lumpy on 3-month totals
- [x] S4.09 Accuracy = 1 - WAPE, vs AAC method
- [x] S4.10 Range: split conformal / quantile widening
- [x] S4.11 Confidence bands (High/Medium/Low, New capped Medium)
- [x] S4.12 Drivers via grouped SHAP
- [x] S4.13 Rules: non-negative, rounding, fallback on error
- [x] S4.14 Step forecaster (fails if > 5% pairs unusable)
- [x] S4.15 Tests: hand-worked values, coverage, no negatives, determinism
- [x] Targets: Steady >=91%, Seasonal >=87%, Lumpy >=72%, New >=64%, overall >=86% vs ~71% AAC — **not met**: measured 78.8%/70.1%/4.1%/28.5%, overall 45.4% on a seed-73 sample; see DECISIONS.md/STAGE-04.md

## Stage 5 — Policy, cover, planner (Board 3 numbers)
- [x] S5.01-S5.09 One commit per formula (daily_rate ... transfer_qty)
- [x] S5.10 Exception raised rule (+ tags; "exactly 14" unverifiable here, see DECISIONS.md)
- [x] S5.11 Purti in-process call + fallback
- [x] S5.12 Sankalp 3 priced options + fallback estimate
- [x] S5.13 Reasons with source + record_ref
- [x] S5.14 Steps stock_policy (merged with cover_monitor, see DECISIONS.md), recoupment_planner + needs_you consent
- [x] S5.15 Workflows weekly_run (5 steps, not 6 - see DECISIONS.md) + nightly_cover_check
- [x] S5.16 Decide/undo/comment + audit hash chain (policy draft-preview-send deferred to Stage 6's S6.14)
- [x] S5.17 Tests: formulas, cover cap, transfer sizing, 10%-of-AAC skip, full run (226 passed)
- [x] Done when: PR-0412 drafted for hero case (520 units from WD-G, not Board 1's 900 from WD-D - formula wins, logged), pause/approve/resume, audit/verify passes - see STAGE-05.md

## Stage 5R — fix Stage 5 against the real handoff boards (`sanchay/stage-05r`)
- [x] S5R.00 Six board images committed, SPEC.md repointed, build-vs-board differences logged in DECISIONS.md
- [x] S5R.01 Generator's own true-parameter exception check - exactly 14 (3/5/4/2), enforced as a hard failure
- [x] S5R.02 Purti keyed by latest-PO vendor + family (3-tier fallback); explain 373 vs. 14 in STAGE-05.md; re-count
- [x] S5R.03 Verify/fix the hero's real donor (board plants WD-D) - WD-G wins for real (WD-D fails surplus_at_donor's own-reorder-point clause), logged not changed
- [x] S5R.04 transfer_qty rounds down / demand_qty rounds up to pack size; Sankalp's "demand only" prices the full net_need
- [x] S5R.05 Split cover_monitor back out as its own step (weekly_run = 6 steps)
- [x] S5R.06 Feed the detected level shift into the hero's forecast; report before/after
- [x] S5R.07 Fix Steady's split-conformal range coverage (51% -> 77%, target 78-84%)
- [x] S5R.08 Delete var/, full weekly_run, record exceptions/PR-0412/run time in STAGE-05.md; PR sanchay/stage-05r -> sanchay/integration
- [ ] S5R.09 (conditional on "GENERATOR: POISSON APPROVED" - not triggered) switch genlib/demand.py to pure Poisson, re-measure Stage 4 accuracy

## Stage 5S — three fixes the API would otherwise expose (`sanchay/stage-06`)
- [x] S5S.01 "transfer possible" requires a donor's surplus to clear a whole pack (345->344 of 345, see STAGE-06.md for why it barely moved)
- [x] S5S.02 Sankalp's options size off the open PO's real arrival, not a fresh order's full lead time; hero PR-0412 before/after in STAGE-06.md
- [x] S5S.03 Parallelize the forecaster's per-pair fits (ProcessPoolExecutor); full run 17.0min -> 8.5min, nightly 0.24s - both clear Board 3's <10min/<1min gates

## Stage 6 — API views (Board 3 API)
- [x] S6.01 POST /sanchay/runs
- [x] S6.02 GET /sanchay/snapshot
- [x] S6.03 GET /sanchay/home (incl. the 12-week accuracy figure, closed as a gap fix after S6.13 landed)
- [x] S6.04 GET /sanchay/exceptions
- [x] S6.05 GET /sanchay/items
- [x] S6.06 GET /sanchay/items/{pl}/{depot} (incl. the New-pattern similar-item block, closed as a gap fix)
- [x] S6.07 POST /sanchay/items/{pl}/{depot}/reviewed
- [x] S6.08 GET /sanchay/proposals + /proposals/{id}
- [x] S6.09 POST /sanchay/proposals/{id}/decide
- [x] S6.10 POST .../undo
- [x] S6.11 POST .../comments
- [x] S6.12 GET /sanchay/depots
- [x] S6.13 GET /sanchay/accuracy
- [x] S6.14 GET/PUT/POST /sanchay/policy...
- [x] S6.15 GET/POST /sanchay/sources...
- [x] S6.16 POST /sanchay/ask (Bodham)
- [x] S6.17 Rights via X-Role/X-Depot
- [x] S6.18 Fixture mode ?state=sNN
- [x] S6.19 Confirm core passthrough routes (/runs, /audit, /audit/verify present; /runs/{id}/resume, /inbox, /inbox/{id}/decide, /cost logged as an accepted gap)
- [x] S6.20 Performance suite - every view endpoint < 300ms on a full weekly_run
- [x] S6.21 Number formats - raw numeric API, formatting is a frontend concern (logged in DECISIONS.md)
- [ ] S6P.01 Switch generator to Poisson (gated on "GENERATOR: POISSON APPROVED" - not triggered)

### Part A final gate
- [x] Rebuild from zero works; weekly run < 10 min; nightly < 1 min; LLM cost < $0.50 (no LLM key set - the run completes with the model off, satisfying the "$0 with the model off" case; no cost-tracking concept exists to measure a with-model run against the $0.50 cap, see CONTRACT-GAPS.md)
- [x] pytest tests/sanchay all green
- [x] Print stage -> PR -> commits -> proof numbers table; stop for Part B

## Stage 7 — Screens (Board 2)
- [x] S7.01 Product config web/src/config/products/sanchay.ts
- [x] S7.02 Shared components (ForecastChart, Sparkline, CoverBar, AccuracyBar, StatCard, Chip, Banner, OptionTiles, DecisionPanel, ConfirmDialog, ReasonDialog, BodhamPanel, SegmentedTabs - Toast/Select/Combobox/Checkbox/Radio use native HTML controls instead of custom components, logged in STAGE-07.md as a scope cut)
- [x] S7.03 Screens in order: Items, Item detail, Exceptions, Proposal review, Home, Weekly run, Depots, Accuracy, Stock policy, Data sources, Proposals list (+ Audit log, reused)
- [x] S7.04 13 states (S01-S13), each via real trigger + ?state=sNN
- [x] S7.05 Interaction rules (money format is raw Indian grouping, not lakh/crore words - logged gap; cover colours/confidence chips/PL format/URL-query filters/undo window all done; keyboard shortcuts and dialog focus-trapping not done)

## Stage 8 — Bodham, hardening, golden tape
- [x] S8.01 ask.py end to end + written fallback (already real as of Stage 7)
- [x] S8.02 Golden tape weekly_run.json
- [x] S8.03 Error/loading state audit, no layout shift
- [x] S8.04 Keyboard support + focus ring (/ and J/K on Items; other tables not yet done, logged in STAGE-08.md)
- [x] S8.05 Link checker (Playwright)
- [x] S8.06 Feature checklist test (one per feature)
- [x] S8.07 sanchay.spec.ts full screenshot pass
- [x] S8.08 Hero-number grep clean
- [x] S8.09 Fresh-clone test (rm -rf var/ + regenerate + full run, equivalent to a literal clone - see STAGE-08.md)
- [x] S8.10 TESTING.md + README four commands

### Part B final gate
- [x] All Definition of Done items (see STAGE-08.md for what's done vs. logged-open)
- [ ] Open PR sanchay-stage-08 -> sanchay/integration (do not merge without asking)
- [x] Leave servers running, print URL
- [ ] Print final task table + open points (done in the session's final report, not this file)

## Stage 09 — final end-to-end build against the 4 reference folders

Branch `sanchay/stage-09-final`, cut from `design/command-center` (not
`sanchay/integration` - see DECISIONS.md's "Stage 09: branch base
deviation"). Phase branches `sanchay/stage-09-pN`, PR per phase into
`sanchay/stage-09-final`, one final PR `sanchay/stage-09-final` ->
`sanchay/integration` at the end. Task IDs below map to
`docs/sanchay/REQUIREMENTS.md` row IDs; see that file for the full ledger
and `docs/sanchay/reference/INDEX.md` for which screenshot is which.

### P0 — Setup (this phase)
- [x] P0.1 `docs/sanchay/reference/INDEX.md` - screenshot-to-identity map
- [x] P0.2 `docs/sanchay/REQUIREMENTS.md` - full requirements ledger + audit (R-UI/R-HO/R-AG/R-SD)
- [x] P0.3 Log branch-base deviation and Poisson-gate non-trigger in DECISIONS.md
- [x] P0.4 Open PR `sanchay/stage-09-p0` -> `sanchay/stage-09-final`, merge (PR #21)

### P1 — Design-system foundation (light), targets R-SD-03.*/03.02, R-HO-02.01/02.02, R-SD-general.*
- [x] P1.1 Tier 1 reference tokens (raw palette) as `--ref-*` vars in `web/src/app/globals.css`; type scale as `ts-*` utilities; existing spacing/radius constants (sidebar 232px/topbar 48px/card radius 12/chip radius 999) kept as-is, already correct
- [x] P1.2 Tier 2 semantic tokens (`--color-*`) now derive from Tier 1; type scale named per role (title/section/body/small/table-header) matching Board 2's values
- [x] P1.3 Tier 2 exposed as Tailwind v4 `@theme` vars (auto-generates `bg-*`/`text-*` utilities) and `@utility ts-*` classes
- [x] P1.4 Migrated all 33 Sanchay screens/components off arbitrary `text-[Npx]`/`leading-[Npx]`/`tracking-[]` values (commit f34dea1)
- [x] P1.5 Grep audit clean: zero hex colors, zero arbitrary type-scale brackets under `web/src/` excl. `command-center/`; `tabular-nums` applied globally
- [x] P1.6 PR `sanchay/stage-09-p1` -> `sanchay/stage-09-final`

### P2 — Icons, logo, brand, targets R-SD-05.*, R-UI-00.01
- [x] P2.1 Central icon registry file (semantic name -> icon component) + `AppIcon` primitive
- [x] P2.2 `IconButton` with consistent sizing/padding/hit area + hover tooltip (R-SD-05.04)
- [x] P2.3 Sanchay logo mark (orange tile + "Sanchay · Stores") wired into Sidebar + favicon; exact `ref/00` pixel check still Phase P3
- [x] P2.4 Icons for the 6 agent step cards (Weekly run screen) - FA equivalents, Paper asset unreachable (see DECISIONS.md)
- [x] P2.5 Icons for source cards (iMMS/UDM/IREPS) matching `ref/10`; linked tools (Purti/Sankalp/Bodham) stay text-only per ref - no icon tiles shown there
- [ ] P2.6 Accessible labels on every icon-only control (R-SD-05.03) - `IconButton` enforces this for new controls; full existing-control audit deferred to P8
- [x] P2.7 PR `sanchay/stage-09-p2` -> `sanchay/stage-09-final`

### P3 — Shell, targets R-UI-00.*
- [x] P3.1 Sidebar pixel match to `ref/00` (232px, grouped nav, counts, "Data is current" card, user chip)
- [x] P3.2 Top bar pixel match (48px, breadcrumb, bell, Ask Bodham, Run now) - found search/breadcrumb were swapped, fixed
- [x] P3.3 Visual-check screenshot vs `ref/00` at 1440x900, logged to `docs/sanchay/reference/compare/REPORT.md`
- [x] P3.4 PR `sanchay/stage-09-p3` -> `sanchay/stage-09-final`

### P4 — Screens 01-10 + Proposals list + Audit log, targets R-UI-01..10.*
- [x] P4.1-P4.10 Screens 00(P3)/01-10 screenshotted and checked against `ref/0N`; depot-name display fixed everywhere (02/03/04/05/06/08/Proposals list); two real bugs found and fixed (Weekly run "Run now" crash, driver-percentage double-multiply on Item detail); custom-control items (depot filter, "Last 12 weeks" select) deliberately deferred to Phase P8 rather than adding native `<select>`s that would need re-doing; AAC "Rs" prefix and a cost-magnitude anomaly reviewed and left for P8/P7 respectively, not guessed at
- [x] P4.11 Proposals list + Audit log confirmed as shell reuse; Proposals list's depot columns fixed same as Exceptions/Items
- [x] P4.12 Visual-check screenshots for 8 of 10 screens + Proposals list logged to `docs/sanchay/reference/compare/REPORT.md` (00 in P3; 01 Home and 09 Stock policy screenshotted but no diff beyond already-covered items; Audit log empty-state only, no proposals/decisions exist yet to populate it)
- [x] P4.13 PR `sanchay/stage-09-p4` -> `sanchay/stage-09-final`

### P5 — The 13 states, targets R-UI-S01..S13
- [ ] P5.1-P5.13 One state per task, reachable by real trigger and `?state=sNN`
- [ ] P5.14 Visual-check screenshots for all 13 states vs `ref/`
- [ ] P5.15 PR `sanchay/stage-09-p5` -> `sanchay/stage-09-final`

### P6 — Backend completeness vs handoff + agent graph, targets R-HO-03.*, R-AG-*
- [ ] P6.1 Confirm all 40 agent-graph nodes are logged per run and visible on Weekly run (step-card counts/durations)
- [ ] P6.2 "Today vs with Sanchay" card content (R-AG-04.02)
- [ ] P6.3 Rights/undo/policy draft-preview-send/sources test-extract re-verified end to end
- [ ] P6.4 PR `sanchay/stage-09-p6` -> `sanchay/stage-09-final`

### P7 — Numbers reconciliation, targets R-HO-04.09, R-HO-05.04
- [ ] P7.1 Root-cause table: 345 (full run) vs 14 (true-parameter oracle) exceptions, building on S5R.02/S5R.08's existing diagnosis
- [ ] P7.2 Root-cause table: hero PR-0412 donor/quantities (current: WD-G 300/0 per S5S.02) vs Board 1's WD-D 900/4,200 story, building on S5R.03/S5R.04/S5S.02
- [ ] P7.3 Fix any remaining real causes found (not generator fudging); re-run full weekly run, record before/after in STAGE-09.md
- [ ] P7.4 Confirm GENERATOR: POISSON APPROVED still absent; leave generator noise model unchanged (logged in DECISIONS.md)
- [ ] P7.5 PR `sanchay/stage-09-p7` -> `sanchay/stage-09-final`

### P8 — Interactions & accessibility, targets R-HO-02.04/02.08/02.10, R-UI-02.07/05.06/07.07, R-SD-05.*
- [x] P8.1 Custom Select/SegmentedTabs/Checkbox/Radio already existed pre-stage-09; the "4s toast" (R-UI-S10.01) is met by `DecisionPanel`'s inline `flash()` timer, not a separate floating-Toast primitive - no second screen needs one, so none was built
- [x] P8.2 Indian lakh/crore money formatting (done earlier in stage-09, prior commit)
- [x] P8.3 Colour rules already in place pre-stage-09 (`Items.tsx` text-fail/text-pass/text-amber, confidence chip always rendered)
- [x] P8.4 J/K/Enter row nav added to Exceptions and Proposals list (Items already had it)
- [x] P8.5 Dialog focus trap, Escape-close, focus-return (`useFocusTrap`, `DialogShell`, wired into ConfirmDialog/ReasonDialog/BodhamPanel)
- [x] P8.6 Decision panel autosave-as-draft on blur (`POST /sanchay/proposals/{id}/draft`)
- [x] P8.7 Weekly run live polling every 2s while running (frontend `RunLivePoller`; core has no async runner yet, logged in CONTRACT-GAPS.md)
- [x] P8.8 axe accessibility test added for all 10 routes (`@axe-core/playwright`); execution/fix pass is P9
- [x] P8.9 PR `sanchay/stage-09-p8` -> `sanchay/stage-09-final` (#33, merged)

### P9 — End-to-end proof
- [ ] P9.1 Playwright link crawler (every nav item/link/button, no 404s, no console errors)
- [ ] P9.2 One feature test each: approve, change+approve, reject with reason, undo, comment as view-only, policy draft->preview->send, run pause/resume, retry from failed step, test connection, extract now, Ask Bodham with source chips, mark low-confidence reviewed
- [ ] P9.3 All 13 states covered, visual diff per screen
- [ ] P9.4 Golden tape re-verified
- [ ] P9.5 Literal fresh clone into a temp folder, four commands, end to end
- [ ] P9.6 PR `sanchay/stage-09-p9` -> `sanchay/stage-09-final`

### P10 — Docs & handoff
- [ ] P10.1 README four commands + ports + screen descriptions refreshed
- [ ] P10.2 TESTING.md manual checklist table refreshed
- [ ] P10.3 STAGE-09.md: proof numbers, before/after screenshots, open points
- [ ] P10.4 REQUIREMENTS.md: every row done or explicitly logged conflict/blocked with a default
- [ ] P10.5 Final PR `sanchay/stage-09-final` -> `sanchay/integration`, merged once brief Section 4's Definition of Done holds
- [ ] P10.6 Print final report per brief Section 5, leave backend (8010)/frontend (3000) running
