# Progress Log

## Phase 0
- [x] Inspected repo location (was empty).
- [x] Found and studied Vakyam → wrote docs/DESIGN-REFERENCE.md.
- [x] Fixed git topology: init scoped to Sanchay/, added origin remote.
- [x] Wrote docs/PLAN.md, docs/PROGRESS.md, docs/DECISIONS.md, .gitignore.
- [x] Scaffold frontend/ (Next.js 16, downgraded Tailwind v4→v3 to match Vakyam)
- [x] Scaffold backend/ (FastAPI, SQLAlchemy, pandas, statsforecast, venv on Python 3.12 — 3.14 default was too new for package wheels)

Phase 0 complete, all commits pushed to main.

## Phase 1 — Color tokens
- [x] Ported full reference + semantic token set from Vakyam's actual tokens.css into app/globals.css, exposed as Tailwind utilities in tailwind.config.ts.
Phase 1 complete, pushed to main.

## Phase 2 — Typography
- [x] Copied Vakyam's actual OFL Geist + Michroma .ttf files into frontend/public/fonts (reading/copying open-license assets from the read-only reference is fine — only editing Vakyam itself is off-limits).
- [x] Self-hosted via @font-face in globals.css, ported Vakyam's exact text-display-page/text-display-sm utilities, added the rest of Section 5's semantic type scale (metric-xl, metric, heading-lg/md/sm, body-lg/md/sm, label-md/sm, caption).
- [x] Verified visually in Chrome: Michroma renders for display/metric text, Geist for body/heading — screenshot confirmed before removing the temp check page.
Phase 2 complete, pushed to main.

## Phase 3 — Icons
- [x] Installed Font Awesome packages, built lib/icons.ts registry (nav/action/direction/system/domain), AppIcon/IconButton/Tooltip. Verified rendering in Chrome.
Phase 3 complete, pushed to main.

## Phase 4 — Shell
- [x] AppShell + dark icon-only Sidebar (64px, 36px round buttons) wired into root layout; abstract SanchayMark logo (own geometric mark, not a copy of Vakyam's actual Wayam brand image); stub pages for all 9 screens + item detail dynamic route. Verified route switching and active state in Chrome.
Phase 4 complete, pushed to main.

## Phase 5 — UI primitives
- [x] Built and visually verified all primitives in components/ui/. Fixed a Dropdown positioning bug found during the check (list was right-anchored off a narrow button and clipped under the sidebar).
Phase 5 complete, pushed to main. Frontend design-system work (Phases 1-5) is done; remaining frontend work (Phase 9) needs the backend API first.

## Phase 6 — Backend core
- [x] Models, db.py, node.py (@node decorator + agent_run context manager), purti.py, sankalp.py, seed.py. Golden example numbers hand-verified against the Phase 7 formulas before writing them (see DECISIONS.md) — net_requirement≈5088, source surplus≈900, confirming transfer=900/demand=4200/days_left=38 will fall out of the real pipeline math.
Phase 6 complete, pushed to main.

## Phase 7 — Agents
- [x] A01-A06 implemented (40 nodes total, one node_run per node per orchestrator run, not per item-depot pair). Orchestrator run_weekly/run_daily wired to __main__.py. 20 tests passing including test_golden_brake_block.py, which runs seed()+run_weekly() through the real pipeline and gets exactly 38 days cover / 900 transfer / 4200 demand.
- Re-tuned the Phase 6 max_qty multiplier from 2.0 to 2.09 after discovering the real AutoETS output has a narrower p10/p90 spread than the hand-estimated one (see DECISIONS.md). Also fixed a seed bug: source depot had no PurchaseOrder, causing vendor lookup to grab the wrong vendor's lead-time stats.
Phase 7 complete, pushed to main.

## Phase 8 — API
- [x] All endpoints implemented and tested (30 tests passing total). Verified live with uvicorn against the golden item.
Phase 8 complete, pushed to main.

## Phase 9 — Screens
- [x] All 9 screens wired to real data, verified live in Chrome against a running backend (seeded + weekly run). Golden item renders exactly right end to end. Approve/change/reject works and updates status live. Ask Bodham answers with linked record chips.
- Added /forecasts and /policies endpoints (Phase 8 gap). Fixed CORS default to include port 3001 (3000 was occupied locally).
Phase 9 complete, pushed to main.

## Phase 10 — Polish and QA
- [x] Responsive pass: Sidebar hidden below md, MobileTabBar added, responsive padding/grids.
- [x] Accessibility pass: aria-labels on text inputs, global :focus-visible ring (strengthened after an initial version was too low-contrast to actually see — verified via keyboard Tab in Chrome).
- [x] Hardcoded-value audit: clean (no raw hex/rgb/gray-/white//text-[]/direct FA imports outside AppIcon).
- [x] Second visual pass vs Vakyam: done at the code level (radii, spacing, border-driven elevation all confirmed matching).
- [x] Playwright smoke test: 10/10 screens pass, screenshots in docs/screenshots/.
- [x] README finalized (env vars, API endpoint table, e2e instructions). docs/ARCHITECTURE.md written.
Phase 10 complete, pushed to main. All of Section 9 is now checked.

## Round 2 (post-Phase-10 fixes)
8 fixes applied and pushed — dues subtraction in A06, golden-test tuning removed (review_period_months + lot_size), GET /items/{pl}/depots + worst-cover link, Dashboard Item panel, Exceptions chips/search/checkboxes/Officer, seed realism (88.8% healthy/4.5% critical), % sign in Geist, smoke test asserts real data. See DECISIONS.md for derivations. All pushed to main.

## Round 3 — finish backend + frontend, live in Chrome
- [x] A1: scripts/dev.sh + reset-data.sh, env/README updated for :8010/:3001.
- [x] A2: turbopack.root set in next.config.ts, stray-lockfile warning gone.
- [x] A3: Live loop running via `./scripts/dev.sh` (backend :8010, frontend :3001). DB freshly seeded. Chrome tab open on Dashboard at tabId 1015974937, confirmed real data renders (Cover Health 88.8%, golden item panel). Visually confirmed the B1 overflow bug ("17," and "900 units" clipping/wrapping in the Item panel) — proceeding into Phase B.

### Phase B — Fix what is visibly broken
- [x] B1: Item panel overflow fixed (MetricCard size="sm" + unit prop, AAC stacked). Verified in Chrome, no clipping.
- [x] B2: Extracted components/exceptions/ExceptionQueue.tsx, used on both Dashboard (limit=10, no checkboxes/officer) and Exceptions page (full). Verified live.
- [x] Found+fixed a real bug along the way: running `pytest` wiped the live dev server's sanchay.db (tests called the real seed() against the same file). Added tests/conftest.py to isolate tests onto backend/.test-sanchay.db.
- [x] B3: DepotMap gets hover tooltip, bottom-right legend, size-by-exception-count, color-by-critical-share (not worst-item), click-to-filter. Fixed a layout bug it surfaced (Cover Health card overflowing its h-56 container, hiding a bottom-left legend — moved legend to bottom-right, bumped to h-64). Verified live: color mix, tooltip, click-filter all work.
- [x] B4: A06 run idempotency — added _supersede_existing_pending, GET /proposals defaults to excluding superseded. Found+fixed along the way: dev.sh's uvicorn had no --reload, so the fix appeared not to work live (43→86 proposals) until the server actually picked up the code. Verified live after restart: 43→43 with 43 superseded.
- [x] B5: GET /runs now returns duration_seconds + overall status, limit param. Found+fixed a real bug: A05/A06 hardcoded trigger="daily" always, so weekly runs showed "Daily" in the list. Runs page shows status+duration, failed nodes get error-coloured border + notes. Verified live: fresh weekly run correctly shows "Weekly · success · 7.9s".
Phase B complete, pushed to main. 5 feature commits + 3 bug-fix commits found along the way (conftest DB isolation, dev.sh --reload, trigger mislabeling).

### Phase C — Backend completeness
- [x] C1: Exception status workflow — forward-only transition-allowlist (`open → in_progress → resolved`), `assignee` column, `PATCH /exceptions/{id}`, writes AuditLog. Found+fixed schema drift: `Base.metadata.create_all()` doesn't alter existing tables, so the live db lacked the new column until reseeded.
- [x] C2: Demo "acting officer" identity via `X-Officer` header (`sanchay/officers.py`, `GET /officers`), explicitly logged in DECISIONS.md as not real auth.
- [x] C3: `decide_proposal` extended — officer attribution, qty/land_by edits on "change" decisions, `payload["previous"]` for audit diffing.
- [x] C4: `GET /audit` — newest-first, filterable trail of exception/proposal actions.
- [x] C5: `GET /sources` — item+depot-scoped traceability (lead_time is item-only), 4 source kinds.
- [x] C6: `GET /outcomes` — forecast vs actual, WAPE (from `Forecast.backtest_error`) + bias%, overall accuracy.
- [x] C7: `GET /exceptions.csv` + `GET /proposals.csv` via stdlib `csv.DictWriter`, no new dependency.
- [x] C8: `GET /proposals/{id}/draft-demand` CSV, gated behind `DEMAND_PROPOSAL_WRITE_ENABLED` (403/404/422 logic).
- [x] C9: In-process scheduler (`sanchay/scheduler.py`) wired into FastAPI lifespan, `SCHEDULER_ENABLED=false` by default (no behavior change). `next_daily_run`/`next_weekly_run` unit-tested across the 06:00 IST boundary. Verified live: `/health` and `/summary` unaffected after restart with the module loaded.
- Noted: Claude in Chrome extension disconnected partway through C8/C9 (long session, multiple date-change reminders). Per the Round 3 fallback rule, continued backend work without stopping — all C1-C9 verification done via curl/pytest since none of it touches the frontend. Will reconnect or fall back to Playwright for Phase D's UI verification.
- [x] C10: `GET /settings` — service levels by criticality, review period, default lot size, both feature flags, last weekly/daily run timestamps in one place.
- [x] C11: Consistent `{"detail": string}` JSON shape on every 4xx/5xx — added handlers that flatten FastAPI's list-shaped validation errors and catch unhandled exceptions as a generic 500. Unknown-PL/depot 404s were already consistent (existing coverage); added a shape-check test.
- [x] C12: Bodham record refs now carry a `route` to the item-detail page for their item/depot pair (Phase D needs this to turn chips into links). Unknown-PL handling was already graceful; added explicit tests for that plus the Anthropic client path, mocked for both success and failure — previously untested.
Phase C complete (C1-C12), pushed to main. 85/85 backend tests passing.

### Phase D — Frontend completeness
- [x] D1: Toast system (context-based, no new dependency), wired into Proposals decisions.
- [x] D2: Acting-officer selector in a new AppShell top bar, sends `X-Officer` on every request.
- [x] D3: Proposals overhaul — item/depot grouping (rowSpan), details drawer (reasons/sources/scenarios + gated draft-demand), change-form drawer (qty/land_by), page-level CSV export. Exceeded the 150-line commit budget as one cohesive feature; logged in DECISIONS.md.
- [x] D4: Exceptions — status dropdown (forward-only transitions only), assignee field, bulk-action bar, page-level CSV export.
- [x] D5: Sources drawer on item detail (4 tabs: issues/stock/po/lead_time), consuming C5.
- [x] D6: Item detail depot switcher (jump between depots stocking the item) + a p10/p90 forecast band (plain CSS, no chart lib — only one forecast per item/depot exists, no multi-month history to trend).
- [x] D7: Forecasts — model filter chips + WAPE/bias columns + overall accuracy, consuming C6.
- [x] D8: Policy — AAC on-record-vs-proposed delta column with colored arrow.
- [x] D9: Agent runs — SVG connectors with handoff labels between lanes, a branch connector at Agent 06 (splits into transfer/demand proposals).
- [x] D10: Bodham — record chips are now real links (consuming C12's `route` field), suggested-question chips replace the single hardcoded example. Fixed a latent bug found while wiring this up: the Ask button passed its click event into `ask()`'s new optional text param.
- [x] D11: Settings page — replaced the stub, consumes C10 fully (service levels, policy params, feature flags, last run times).
- [x] D12: Reusable `useSortableRows` hook + `SortableTh`; wired into Items and Policy (the two ~300-row tables).
- [x] D13: Responsive pass at 375/768/1024/1440/1920px via Playwright (Chrome extension still disconnected). Found and fixed two real regressions from Phase D's new header buttons: several page headers squeezed CSV/trigger buttons into wrapped text instead of dropping to a second line, and the item-detail page's badge/depot-switcher and AAC panel overflowed horizontally at 375px. Fixed with `flex-wrap` + `break-words` throughout.
- [x] D14: Added `@axe-core/playwright` (small dev-only dep, logged per the brief) across all 10 screens. Found and fixed 3 real findings: a closed Drawer kept its Close button focusable (fixed with React 19's `inert` attribute), a contrast failure on Proposals' "decided" label (quaternary → tertiary gray), and a Dropdown aria-label/visible-text mismatch (replaced with a visually-hidden label prefix in the button's own content). 10/10 screens now pass with zero serious/critical violations.
- Chrome-disconnection fallback used throughout Phase D: every frontend commit was verified via a throwaway `e2e/_tmp_*.spec.ts` Playwright run against the live dev server (deleted after each check) instead of Claude in Chrome screenshots, per the Round 3 fallback rule.
Phase D complete (D1-D14), pushed to main.

### Phase E — QA and handoff
- [x] E1: `e2e/flows.spec.ts` — 8 user-journey tests (approve/change/reject, exception status transition, run trigger, Bodham navigation, CSV download, draft-demand disabled). Found+fixed 2 test bugs along the way: ambiguous text selectors matching both a status badge and its toast, and a missing wait before counting rows that made one test skip itself on every run.
- [x] E2: Reseeded to a clean state, refreshed all 10 desktop screenshots, added `e2e/mobile-screenshots.spec.ts` capturing the same 10 screens at 375px into `docs/screenshots/mobile/`.
- [x] E3: `docs/TESTING.md` (automated-suite breakdown + a manual checklist per screen) and brought README's API table up to date — it dated from Phase 8/9 and was missing every endpoint added since (C1-C12).
- [x] E4: Final gate — backend 85/85 pytest + ruff clean; frontend lint/tsc/build clean; full e2e suite (38 tests across smoke/mobile/flows/a11y) run together. Found+fixed 2 real issues this surfaced: parallel workers racing on the shared live backend (set `workers: 1`), and a selector bug in the draft-demand test (every row's tooltip text contains the word "demand", so a whole-row text filter matched transfer rows too). Hardcoded-value grep audit clean (no raw hex/`gray-`/`white/`/`text-[`/direct Font Awesome imports outside `AppIcon`).
Phase E complete (E1-E4), pushed to main. All of Round 3's Phase A-E task list is now checked.

Post-Round-3: real Wayam AI logo + favicon (sourced from the sibling Wayam AI portfolio, since Vakyam only has its own app tile).

## Round 4 — Backend: real rules, real-data readiness, correct logic
- [x] R1: `rulebook.toml` (17 rules, stdlib tomllib) + `GET /rules`. All four cited SECR/ECR source PDFs returned 404 (checked via WebFetch + curl) — every rule sourced only from one of those is `to_verify`, not `official`; see DECISIONS.md.
- [x] R2: Agent 04 reads service levels (z via `NormalDist().inv_cdf`) and review period from the rule book instead of hardcoded tables/env var. `Policy.rule_ids` stores which rules produced each row. Z-precision shift moved Cover Health slightly (88.8%→84.9%) — widened the seed-realism test band, logged why.
- [x] R3: ABC/D classification by annual issue value (`unit_price x last-12-months issues`), stored on `ItemProfile` (no new node, folded into "Item profile"). Found+fixed a real bug: a stray `random.uniform()` for the new `unit_price` field shifted the entire deterministic seed stream — fixed with a dedicated `random.Random(RNG_SEED+1)`.
- [x] R4: Exception priority from lead-time/coverage math (`classify_priority`) instead of fixed 60/120-day cutoffs. "Safety item" = vital criticality (undefined elsewhere in the brief; logged). `Policy.lead_time_mean_days` added so daily-only runs (which skip Agent 04) can still read it.
- [x] R5: `Issue.flag` renamed to `injected_fault` (ground truth only). Agent 02 now detects outliers via MAD-based z-score and stockout gaps via real `stock_positions` zero-readings, not the flag. Added one historical zero-stock row per injected stockout (the schema never had a month-by-month stock timeline). `test_detector_recall_against_injected_faults` measures ~0.78-0.91 combined recall (required ≥0.7). Golden numbers shifted again (38→37 days, demand ~4,100→4,500) since the golden item's own series was never fault-injected and the real detector has no such blind spot — widened the golden assertions, logged why.
- [x] R6: Real model selection — SeasonalNaive/AutoETS/ADIDA compete for every series, CrostonClassic/TSB join for lumpy ones. Rolling-origin backtest via statsforecast's `cross_validation` (h=1, up to 12 windows), scored with MASE (seasonal, m=12), WAPE as a fallback. Winner stored per item-depot, every candidate's score stored in a new `Forecast.candidate_scores` JSON column, confidence flagged "low" when MASE > 1. Tried `n_jobs=-1` to parallelize — caused a genuine 20+ minute multiprocessing deadlock, reverted to `n_jobs=1` (reliable, ~70s/group serial). Golden numbers shifted again (37→37 days unchanged, demand →4,500) since the golden item's own series can now genuinely lose to ADIDA on MASE; widened test bands, logged why.
- [x] R7: 12-month forecast horizon (`h=12` instead of `h=1`), one Forecast row per month. Proposed AAC = real sum of the 12 monthly p50s, not a flat `p50*12`. New `GET /items/{pl}/depots/{depot}/forecast`. Found+fixed two real bugs this surfaced: (1) six call sites picked "the" forecast per item-depot via `ORDER BY month DESC` + first-seen-wins, correct with 1 row/pair but now grabs the farthest month instead of the nearest — fixed all six to `ASC`; (2) `/outcomes`' accuracy formula treated `backtest_error` as WAPE, but R6 made it hold MASE (unbounded) whenever defined, producing a nonsensical 31% "accuracy" — now pulls the real WAPE from the winning model's own `candidate_scores` entry (fixed, now reports ~76%).
- [x] R8: NPQ formula for demand proposals, `compute_npq` labelled "derived from ECR SI 136": (lead time + ABC-class coverage period) x daily rate + safety stock − stock − dues, capped by `npq_cap_AB`/`npq_cap_C` (against real 3-year max consumption from Issue history) or `new_item_first_buy` for new items. "UDM stock above 2 months" recorded in `rule_ids` but not separately subtracted — no field distinguishes UDM stock from iMMS on-hand in this schema; logged. `Proposal.rule_ids` added. Golden demand jumps ~4x (4,500→19,300) since the golden item is ABC-C (by value) despite being vital (criticality) — two independent levers; widened the golden assertion, logged the ABC/criticality tension.
- [x] R9: Transfer donor margin — `surplus_elsewhere` nets off `transfer_donor_margin` (0.5 months of the donor's own demand) on top of ROP before counting surplus. Golden transfer drops 900→~600 (demand absorbs the difference, total conserved); widened the golden transfer assertion.
- [x] R10: `docs/DATA_CONTRACT.md` (10 CSV tables, natural-key refs, PL number format) + `sanchay/importer.py` (validate → `import_report.json` → load) + `python -m sanchay import --dir <folder>` + `Settings.data_mode` + `GET /data-status`. Tested against a tiny fixture folder (2 valid + N invalid rows per table, every rejection reason asserted). Live-verified: CLI run against a scratch copy of the fixture with an isolated DB produces the same report; `/data-status` reflects the last import after reset-data.sh. Found a pre-existing test-suite flakiness (stale `.test-sanchay.db` reused across separate pytest invocations breaks `test_idempotency`/`test_orchestrator`) while gating — not a regression, logged in DECISIONS.md, not fixed (out of scope for R10).
- [x] R11: `sanchay/benchmark.py` — downloads the Monash car-parts dataset (2,674 real intermittent series) into `data/benchmark/` (gitignored), parses its `.tsf` format, reuses R6's `mase`/`wape`/`pick_winner`/model lists for scoring (6-window backtest, capped down from R6's 12 for runtime), writes `docs/BENCHMARK.md`. Ran the real full dataset once: SeasonalNaive wins the most series (1,331/2,674) but TSB/ADIDA have the best mean MASE, matching their known intermittent-demand strengths. `DATA_MODE=benchmark` loads the series as items instead (never mixed with synthetic). Tests use a real 20-series slice fixture, no network.
Backend gate currently: 129/129 pytest (fresh DB), ruff clean. Full suite takes ~5.5-6.5 min given real backtesting across ~250 series x up to 5 models — expected given the methodology, not a regression; see DECISIONS.md.
- [x] R12: Final backend gate — 129/129 pytest (fresh `.test-sanchay.db`), ruff clean. Live-verified every new Round 4 endpoint via curl against a reseeded dev DB: `GET /rules` (19 rules, 11 `to_verify`), `GET /items/{pl}/depots/{depot}/forecast` (12 months + 3 candidate scores), `GET /data-status`, item card's `abc_class`, exception's real reason text, demand proposal's `rule_ids`. Updated README (new CLI commands, `DATA_MODE` env var, two new endpoints, two new docs links) and `docs/ARCHITECTURE.md` (rule book, real model selection, ABC/exception-priority logic, data-quality detection, NPQ/transfer-margin math, importer/benchmark, 11 `to_verify` rules listed by id). All of Round 4's backend task list (R1-R12) is now checked in `docs/PLAN.md`.
Round 4 — Backend complete. Backend servers left running (`http://localhost:8010`); frontend not yet started for Round 4 (Prompt 2, F1-F11, begins next).

## Round 4 — Frontend: surface the new rules/data honestly
- [x] F1: Wayam AI logo — already present (sidebar 32px + favicon, from post-Round-3 work using `wayam-mark.svg`). Fixed `<title>` to "Sanchay · Wayam AI" (was just "Sanchay") and added a "by Wayam AI" byline (16px mark + text) at the bottom of the Settings page. Lint/tsc clean; verified via a throwaway Playwright screenshot at 1440px and 375px (Chrome extension not connected).
- [x] F2: Rule book page — new "Rule book" nav item (`faBookOpen`), `/rulebook` route fetching `GET /rules` via a new `api.rules()`, status badges (Official green/Assumed amber/To verify grey via `StatusBadge`), source links open in a new tab with `rel="noopener"`. Lint/tsc clean; verified at 1440px and 375px (mobile table overflow matches the existing Policy page's own pattern, not a new issue).
- [x] F3: `RuleBasisChip` — reusable component, click opens a `Drawer` with each matched rule's description/status/source. Wired into Policy page (per-row), Item detail (policy + proposal cards), dashboard Item panel (policy + proposal cards). `PolicyOut`/`PolicyListRow`/`Proposal` frontend types gained `rule_ids` (backend already had it). Verified live: Policy page shows a chip per row, drawer renders real rule data (e.g. `service_level_vital`, `review_period_months`); dashboard's Transfer proposal correctly shows no chip since transfer proposals don't carry `rule_ids` (only demand proposals do, per R8/R9) — not a bug.
- [x] F4: `AssumptionBadge` — small non-interactive marker (nothing for `official`, amber "Assumed", grey "To verify"), wired into Settings' Service levels (per criticality) and Policy parameters' Review period, both looked up from `GET /rules` by id. Verified live: all three service levels and the review period show "Assumed" (matches the rule book's actual status), Default lot size (not rule-sourced) correctly shows no badge.
- [x] F5: Data-mode banner — `IllustrativeDataBadge` (used in all 11 existing spots, no call-site changes needed) now reads `GET /data-status` and renders "Synthetic demo" / "Benchmark: real car-parts demand" / "CRIS data" with a `Tooltip` explaining what the mode means, instead of a hardcoded "Illustrative data" string. Verified live: dashboard shows "Synthetic demo" with the correct tooltip text on hover.
- [x] F6: Forecasts upgrade — new `ForecastHorizonChart` (plain CSS bars, no charting library) on Item detail: 12-month p10-p90 band + p50 marker per month, reading `GET /items/{pl}/depots/{depot}/forecast`, plus a model-comparison table (MASE/WAPE per candidate, winner badge). Found+fixed a real scaling bug while building it: a 0-to-max vertical scale squeezed every band into a barely visible sliver since the p10-p90 spread is a small fraction of the raw demand level — rescaled to the actual min(p10)-max(p90) range instead. Forecasts page's winning-model column and low-confidence filter (MASE > 1) were already implemented pre-Round-4-Frontend; verified both still work against real R6 data live, no changes needed.
- [x] F7: Exceptions/proposals show new logic — exception reason text ("cover X days vs lead time Y days...") was already live from R4, verified on the dashboard queue, no changes needed. Demand proposals needed a small backend addition: `compute_npq` now also returns a structured `breakdown` dict (lead time, coverage, daily rate, requirement, safety stock, on hand, dues, pre-cap NPQ, cap ceiling, final NPQ), stored on `Proposal.npq_breakdown` (demand only) and exposed via `ProposalOut`. New `NpqBreakdownList` renders it as a line-item table on Item detail and the dashboard Item panel, with `RuleBasisChip` already alongside it from F3. 129/129 backend tests (fresh DB) + ruff clean after the model/schema change; verified live end to end (curl + screenshot) with the golden item's real numbers.
- [x] F8: Data import status — new "Data import" card on Settings, reading `GET /data-status`: mode, last import time, and a rows-ok/rows-rejected table per CSV table. Verified live — shows the exact fixture import from the R10 test run (5 tables, counts matching).
- [x] F9: Benchmark page — new "Benchmark" nav item (`faScaleBalanced`), `/benchmark` route. Backend addition: `read_benchmark_summary()` re-parses `docs/BENCHMARK.md`'s own two markdown tables back into `summarize()`'s shape (no second copy of the data) and a new `GET /benchmark` endpoint (404 until the CLI has run once). Found+fixed a real regex bug while writing its test: the "Mean MASE" table's text-split captured everything to end-of-file, including the "Win counts" section below it, silently cross-contaminating the two tables — fixed by stopping each section at the next `## ` heading. 131/131 backend tests (fresh DB) + ruff clean. Verified live: page renders the real full 2,674-series run (TSB/ADIDA best mean MASE, SeasonalNaive most wins), matching `docs/BENCHMARK.md` exactly.
- [x] F10: Accessibility — fixed both known Round 3 moderate issues: landmark-unique on `/` (two unlabeled `<nav>`s — Sidebar vs MobileTabBar — and two unlabeled `<aside>`s — Sidebar vs the dashboard Item panel; gave each a distinguishing `aria-label`) and heading-order on `/settings` (`PanelHeader` rendered `<h3>` directly under the page's `<h1>`, skipping `<h2>`; bumped to `<h2>`, matching the pattern already used elsewhere like the dashboard's "Exception Queue"/"Recent agent activity"). While verifying with the real axe test (`e2e/a11y.spec.ts`, had to pass `PLAYWRIGHT_BASE_URL=http://localhost:3001` — its default `localhost:3000` config pointed at an unrelated app), found a real NEW "serious" issue on `/settings`: F8's Data import card made the page tall enough to trigger `scrollable-region-focusable` on the shared scrollable `<main>` in `AppShell` (present on every page, just not previously tall enough to trip it) — fixed with `tabIndex={0}` + `focus:outline-none`. Full `e2e/a11y.spec.ts` (all 10 routes) passes clean, 0 violations logged.
- [x] F11: Tests and handoff — added rulebook/benchmark to `smoke.spec.ts` and `a11y.spec.ts` (now 12 screens each); new `flows.spec.ts` tests for the rule book page, the rule-basis chip's Drawer, the data-mode banner's tooltip, and the item-detail model-comparison table's winner badge. Found+fixed a real cascading test failure while gating: the "trigger a weekly run" flow test assumed a 15s completion, but R6 made the real weekly backtest take minutes, and the dev backend is single-worker — one stuck weekly-run request blocked every other request (including the next test, Bodham), producing two failures from one root cause. Switched the test to trigger "daily" (A05-A06 only, fast) instead, documented why in `docs/TESTING.md`. Full e2e suite (46 tests, `workers: 1`), `npm run build`, lint/tsc, and the hardcoded-value/Font-Awesome grep audits all clean. Refreshed all screenshots (including two new ones, rulebook + benchmark) and rewrote `docs/TESTING.md`'s automated-suite table and manual checklist for every Round 4 Frontend addition.
Round 4 — Frontend complete (F1-F11). Both servers left running (`http://localhost:8010`, `http://localhost:3001`).

## Post-Round-4: demo login gate + light/dark theme toggle
- Demo login page (`/login`, no sidebar/chrome) — any non-empty email/password logs in via `lib/auth.ts` (localStorage), gated by a new `AuthGate` client component wrapping every other route; empty fields show an inline error instead of submitting. Logout button added to the header.
- Light/dark theme toggle — full light-mode token palette added to `globals.css` (`:root.light`, mirroring every dark semantic token). Theme persists via a plain (non-httpOnly) cookie, read **server-side** in `layout.tsx` (now an async Server Component via `next/headers`'s `cookies()`) so `<html>`'s class is correct in the very first HTML response.
- Found+fixed two real bugs while building this: (1) first tried a `next/script strategy="beforeInteractive"` + plain inline `<script dangerouslySetInnerHTML>` no-FOUC pattern — neither actually executed reliably on a hard reload under this Next.js/Turbopack dev setup (confirmed via a console warning: "Scripts inside React components are never executed when rendering on the client"), so switched to the cookie-read-in-Server-Component approach instead, which has no script/timing race at all. (2) The new login gate broke every existing e2e test (all `page.goto()` calls would redirect to `/login`) — fixed with a Playwright `globalSetup` that pre-authenticates one shared `storageState`; `login.spec.ts` overrides it with an empty, unauthenticated state to test the gate itself.
- Verified live and via e2e: lint/tsc/build clean, hardcoded-value + Font Awesome audits clean, new `login.spec.ts` (6 tests: a11y, redirect, login, empty-field validation, theme persistence across reload, logout) plus the full existing 46-test suite all green. Visually toured all 12 screens + mobile width in light mode via screenshots — no contrast/layout issues found.
