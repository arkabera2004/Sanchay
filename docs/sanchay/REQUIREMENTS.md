# Sanchay — Stage 09 requirements ledger

One row per checkable requirement drawn from the four reference folders
(`ref/`, `developerhandoff/`, `agentgraph/`, `systemdesignprompt/`), read in
full 2026-12-22 (see `docs/sanchay/reference/INDEX.md` for which screenshot is
which). Status is `done` / `partial` / `missing` / `conflict`, each with
evidence. This ledger is the audit that Phases P1-P10 close against; update a
row's status in place as work lands, do not duplicate rows.

Where this ledger's own audit already matches work logged in `PLAN.md`,
`DECISIONS.md`, `CONTRACT-GAPS.md` or a `stages/STAGE-0N.md` file, that file is
cited as evidence rather than re-describing the same finding.

Legend: **done** = built and verified; **partial** = built but with a known,
logged gap; **missing** = not built; **conflict** = two sources disagree, a
default is in use, logged in DECISIONS.md.

---

## R-UI — screens and states (`ref/`)

### R-UI-00 Shell template

| ID | Requirement | Status | Evidence |
|---|---|---|---|
| R-UI-00.01 | Sidebar 232px wide, orange tile + "Sanchay · Stores" wordmark at top | done | 232px `--sidebar-width` token; `Logo` component renders tile + "Sanchay"/"Stores" sentence-case tag, pixel-checked against `ref/00` (`docs/sanchay/reference/compare/00-shell-*.png`) |
| R-UI-00.02 | Nav groups: (ungrouped) Home, Exceptions (count chip), Weekly run (day chip); PLANNING: Items (count), Depots (count), Proposals (count); MODELS: Forecast accuracy, Stock policy; WORKSPACE: Data sources, Audit log | done | groups/order match `ref/00`; Exceptions count is amber, Weekly run shows "Mon", other counts use `en-IN` thousands separators (commit `1f6d49e`) |
| R-UI-00.03 | "Data is current / Last extract / Mode" card above the user chip, bottom of sidebar | done | two-column label/value layout matching `ref/00` (commit `1f6d49e`); "Last extract" value format ("Today 02:10" vs raw date) is a separate date-format gap, Phase P8 |
| R-UI-00.04 | User chip: role name + depot scope (e.g. "Stores Officer / Wagon depot stores") | done | matches `GET /sanchay/snapshot` rights model (S6.17); pixel-checked, unchanged from P0 audit |
| R-UI-00.05 | Top bar 48px: breadcrumb/page title left, bell icon, "Ask Bodham" button, "Run now" button right | done | 48px `--topbar-height` token already correct; `Breadcrumb` component added for the left slot (commit `66f1e77`, was missing - search box was there instead); bell/Ask Bodham/Run now order matches `ref/00` |
| R-UI-00.06 | Search PL number or item, sidebar top, below logo | done | moved from top bar into Sidebar below `Logo` (commit `66f1e77`), matching `ref/00`'s actual position |

### R-UI-01 Home · Monday brief

| ID | Requirement | Status | Evidence |
|---|---|---|---|
| R-UI-01.01 | Page title "Monday brief" + one-line summary ("Week of 7 December. 2,840 items across 12 depots were checked overnight. N need a decision from you.") | done | `GET /sanchay/home` (S6.03) |
| R-UI-01.02 | Three status chips: "N below reorder point" (amber), "N under 30 days" (red), "Run finished HH:MM" (green) | done | matches `ref/01` |
| R-UI-01.03 | Four stat cards: Items at risk, Median days of cover, Proposals waiting, Forecast accuracy (12 weeks) — each with a one-line sub-caption | done | STAGE-06.md S6.03 closed the 12-week accuracy gap |
| R-UI-01.04 | "Decide first" list, ranked by days left then criticality, max 4 rows + "N more items below reorder point" + "Open the exception queue" link | done | matches `ref/01`'s row shape (days/title/depot/tag/Review button) |
| R-UI-01.05 | "What changed this week" panel: 4 rows (AAC moved >10%, vendor lead time grew, depots with surplus, low-confidence forecasts) | done | per `GET /sanchay/home` |
| R-UI-01.06 | "Items below reorder point, by depot" bar list, top 3 named + "N others" | done | matches `ref/01` |

### R-UI-02 Exceptions · Queue

| ID | Requirement | Status | Evidence |
|---|---|---|---|
| R-UI-02.01 | Title + "N items are below their reorder point. Sorted by days of cover left." | done | `GET /sanchay/exceptions` (S6.04) |
| R-UI-02.02 | 4 summary chips: under 30 days / safety items / transfer possible / low confidence | done | matches `ref/02` |
| R-UI-02.03 | Tab row: All N / Safety N / Transfer possible N / Waiting on order N | done | tabs implemented per STAGE-07.md |
| R-UI-02.04 | Depot filter dropdown + Export button, top right | partial | Export present; dropdown is a native `<select>`, not the custom Select (see R-SD-05.01) |
| R-UI-02.05 | Table columns: Days left, Item and PL number, Depot, On hand, Reorder point, Forecast a month, Open order (date + late/on-time chip), Why, Action (Review button) | done | matches `ref/02`; Depot column showed raw `WD-X` codes until P4's visual check, fixed via `depotName()` (commit `90aedd9`) |
| R-UI-02.06 | Pagination "Showing N of M" + Next | done | per S6.04 |
| R-UI-02.07 | J/K keyboard row nav + Enter opens row, same as Items | missing | STAGE-08.md S8.04: only Items has it; logged gap, closes in Phase P8 |

### R-UI-03 Items · List

| ID | Requirement | Status | Evidence |
|---|---|---|---|
| R-UI-03.01 | Title + "2,840 item and depot pairs. Forecast, stock policy and cover for each." | done | `GET /sanchay/items` (S6.05) |
| R-UI-03.02 | Search box + 4 filter dropdowns (Depot, Pattern, Criticality, Status) + Export | partial | filters present; native `<select>`s, not custom Select (R-SD-05.01) |
| R-UI-03.03 | Columns: Item and PL number, Depot, Pattern chip, Forecast a month, AAC on record, Proposed AAC (+change%, coloured), Safety stock, Days of cover (number + bar), Confidence chip | done | matches `ref/03`; sparkline column present per S6.05; Depot column fixed to show full names (commit `90aedd9`); AAC columns intentionally show money (`Rs ...`) - ref's mockup omits the prefix for brevity, formatMoney() is a deliberate earlier-session choice (Items.tsx), not re-litigated here |
| R-UI-03.04 | Pagination "1 to 10 of 2,840", Previous/Next | done | per S6.05 |
| R-UI-03.05 | `/` focuses search, J/K + Enter row nav | done | STAGE-08.md S8.04 (Items only) |
| R-UI-03.06 | Search debounce 250ms, matches PL number with/without spaces | done | per H2 interaction rules; STAGE-07.md fixed multi-word search space-stripping bug |
| R-UI-03.07 | Filters/sort/page kept in URL query | done | per H2 interaction rules, STAGE-07.md |

### R-UI-04 Item · Forecast and policy

| ID | Requirement | Status | Evidence |
|---|---|---|---|
| R-UI-04.01 | Breadcrumb Items / {item name} / {depot}; title; chips (criticality, pattern, confidence); "Ask Bodham about this item" + "Review proposal"/"Mark as reviewed" buttons | done | `GET /sanchay/items/{pl}/{depot}` (S6.06) |
| R-UI-04.02 | Tabs: Forecast, Stock policy, History, Sources | done | `SegmentedTabs` on Item detail (Stage 09 P5) - audit corrected: STAGE-07.md itself logged this as NOT done ("folded into Forecast"), the earlier Stage 09 P0 audit wrongly copied the row status without checking the code |
| R-UI-04.03 | Forecast chart: Actual line, Forecast line, Likely range band, AAC-on-record dashed line, Today marker | done | `ForecastChart` component (S7.02) |
| R-UI-04.04 | Below-chart strip: Next month figure, Likely range, Model name, Backtest accuracy | done | per `ref/04` |
| R-UI-04.05 | Cover card: days-left number + bar, On hand, Reorder point, Safety stock, Open order (qty/date/late chip/source) | done | per `ref/04` |
| R-UI-04.06 | AAC card: On record vs Proposed (+change%), 3 bullet reasons | done | per `ref/04` |
| R-UI-04.07 | "What drives this forecast" bars: Season/Fleet holdings/Overhaul schedule %, sums to 100 | done | `sanchay_driver` table (S4.12 grouped SHAP) |
| R-UI-04.08 | Similar-item block when pattern is New (Why this similar item, weighted bars) | done | CONTRACT-GAPS.md: closed as a gap fix (reads `drivers_json`) |

### R-UI-05 Proposal · Review and approve

| ID | Requirement | Status | Evidence |
|---|---|---|---|
| R-UI-05.01 | Title "Proposal PR-NNNN" + status chip + item/PL/depot/drafted-at line + "Open item" | done | `GET /sanchay/proposals/{id}` (S6.08) |
| R-UI-05.02 | "What is proposed" A/B cards with the recommended-vs-alternative tag ("Closes the gap now" / "Lead time N to M days") | done | per `ref/05` |
| R-UI-05.03 | "Options priced by Sankalp": 3 tiles (A+B Recommended, B only, Wait for the late order), each with Days without stock, Cost now, Wagons held up, Risk | done | `OptionTiles` (S7.02), Sankalp integration (S5.12) |
| R-UI-05.04 | "Reasons and sources": each row is a source chip (UDM/iMMS/IREPS/Purti) + sentence + "Open record" link | done | `sanchay_reason` table, `build_reasons()` |
| R-UI-05.05 | "Your decision" panel: Transfer quantity / Demand quantity fields, Note textarea, Approve (primary), Change and approve / Reject (secondary) | done | `DecisionPanel` (S7.02) |
| R-UI-05.06 | Decision panel saves quantity edits as a draft on blur | missing | H2 interaction rule; not implemented, logged gap, Phase P8 |
| R-UI-05.07 | "Timeline" list: Shortage detected / Proposal drafted / Options priced / Waiting for your decision (or decided) | done | per `ref/05` |

### R-UI-06 Depots · Cover

| ID | Requirement | Status | Evidence |
|---|---|---|---|
| R-UI-06.01 | Title + 2 chips (depots with items under 30 days / depots with surplus) | done | `GET /sanchay/depots` (S6.12) |
| R-UI-06.02 | 12 depot cards, 4x3 grid: name, optional status tag (below reorder / surplus), Items held, cover bar + days | done | matches `ref/06` |
| R-UI-06.03 | "Transfer opportunities" table: Item, From, To, Quantity, Days of cover gained, Open proposal | done | planner's surplus/transfer logic (S5.09); From/To showed raw codes while the depot cards above already used full names - fixed (commit `f6d7443`) |

### R-UI-07 Weekly run · Live

| ID | Requirement | Status | Evidence |
|---|---|---|---|
| R-UI-07.01 | Title + status chip (Running/Done/Failed/Paused) + "Started at HH:MM. Step N of 6. About M minutes left." | done | `GET /runs/{id}` (core passthrough, S6.19); verified against a real end-to-end run (`5705c18b-...`, paused at Recoupment Planner) after the P4 "Run now" crash fix |
| R-UI-07.02 | 6 step cards with icon, name, state (Done·Nmin / Running / Waiting / Failed) + one-line count | done | matches `agentgraph` 6-agent icons (P2); STAGE-05r S5R.05 restored 6 real steps; verified rendering all 6 states (5 done + 1 waiting) from a real run |
| R-UI-07.03 | Pause / Stop run buttons while running | partial | buttons exist in UI per STAGE-07.md; core has no true pause/resume runner (logged gap below, R-HO-03.09) |
| R-UI-07.04 | Live log: timestamped lines matching `ctx.log` sentences (e.g. "Forecaster: 2,840 models backtested") | done | per workflow step `ctx.log` calls |
| R-UI-07.05 | "This run so far": Items read, Issue rows, Models fitted, Items with a new safety stock | done | per `ref/07` |
| R-UI-07.06 | "Previous runs" table: Date, Duration, Exceptions, Status | done | per `ref/07` |
| R-UI-07.07 | Polls `GET /runs/{id}` every 2 seconds while running, stops on done/failed/paused | missing | STAGE-07.md logged gap: "no true live polling (core has no async runner)"; Phase P8 |

### R-UI-08 Forecast accuracy

| ID | Requirement | Status | Evidence |
|---|---|---|---|
| R-UI-08.01 | Title + sub-line + "Last 12 weeks" selector | partial | present; selector is native `<select>` |
| R-UI-08.02 | 4 stat cards: Sanchay accuracy, AAC method, Bias, Low confidence items | done | `GET /sanchay/accuracy` (S6.13) |
| R-UI-08.03 | "Accuracy by week" dual-line chart (Sanchay vs AAC method) | done | per `ref/08` |
| R-UI-08.04 | "Largest misses" list: item/depot, Forecast vs actual, signed % diff, Open link | done | per `ref/08` |
| R-UI-08.05 | "By demand pattern" table: Pattern, Items, Model used, Sanchay accuracy (+ bar), AAC method, Difference | done | per `ref/08` |

### R-UI-09 Stock policy

| ID | Requirement | Status | Evidence |
|---|---|---|---|
| R-UI-09.01 | "Service level by criticality" table: 4 classes, editable Service level/Review/Most cover allowed, "was N%" diff chip on edited row | done | `GET/PUT /sanchay/policy` (S6.14) |
| R-UI-09.02 | "Lead time used" radio group: Real lead time from Purti / Fixed from PO | partial | radio group is a native control, not the custom Radio (R-SD-05.01) |
| R-UI-09.03 | "Forecast horizon and rounding" read-only rows | done | per `ref/09` |
| R-UI-09.04 | "If this draft is applied" preview card: items change count, safety stock %, items newly below reorder, stock value Rs | done | `POST /sanchay/policy/draft/preview` |
| R-UI-09.05 | "Change history" list with approver/date | done | per `ref/09` |
| R-UI-09.06 | Save as draft / Send for approval buttons | done | `PUT policy/draft`, `POST policy/draft/send` (S6.14) |

### R-UI-10 Data sources

| ID | Requirement | Status | Evidence |
|---|---|---|---|
| R-UI-10.01 | 3 source cards (iMMS/UDM/IREPS): Connected chip, description, Last extract, Rows read, Method, Test connection button | done | `GET/POST /sanchay/sources` (S6.15) |
| R-UI-10.02 | "Linked tools" row: Purti/Sankalp/Bodham, Linked chip, description, Settings link | partial | `web/src/screens/sanchay/Sources.tsx` has the cards/chip/description; the "Settings" link shown in `ref/10` is not rendered - corrected from an over-claimed "done" during P0 audit; P4 to add |
| R-UI-10.03 | "Extract history" table: Time, Source, Rows, Duration, Result, Note | done | `sanchay_extract_log` |
| R-UI-10.04 | "Run extract now" button, top right | done | `POST /sanchay/sources/extract` |

### R-UI states (S01-S13)

| ID | Requirement | Status | Evidence |
|---|---|---|---|
| R-UI-S01.01 | First use: "Set up Sanchay" page, 3-step card row, all sidebar counts 0 | done | reachable via `?state=s01` (S6.18) |
| R-UI-S02.01 | Items loading: skeleton filter bar + 8 skeleton rows, spinner line under title | done | `loading.tsx` (S8.03) |
| R-UI-S03.01 | Exceptions all clear: green tick, "All 2,840 items have enough cover", next-check line, "Closest to reorder point" list | done | reachable via trigger (empty exceptions) + `?state=s03` |
| R-UI-S04.01 | Items no results: search icon, "No item matches...", Search all depots / Clear filters / Ask to add this item | done | per S7.04 |
| R-UI-S05.01 | Home stale: amber banner "The iMMS extract failed at HH:MM...", Retry extract/See details, stat cards show "as of Saturday" | done | per S7.04 |
| R-UI-S06.01 | Item low confidence: amber "Low confidence" banner with backtest %, "Why confidence is low" bullet card | done | per S7.04 |
| R-UI-S07.01 | Item new, no history: violet banner naming the similar item, dashed similar-item line on chart, "Why this similar item" card | done | per S7.04 |
| R-UI-S08.01 | Ask Bodham panel: 440px slide-over, question bubble, answer with "What it means" figures, source chips, follow-up question buttons | done | `BodhamPanel` (S7.02), `ask.py` (S8.01) |
| R-UI-S09.01 | Approve confirm dialog: 3 figures, required "I have checked stock..." checkbox gating Approve | partial | `ConfirmDialog` exists; checkbox-gates-button behaviour and focus trap need a check (R-SD-05 below) |
| R-UI-S10.01 | Approved: green banner with "Approved by you at HH:MM" + Copy reference, Undo within 30 minutes button, timeline grows, 4s toast | partial | undo window exists (S5.16); toast and focus-return need a check |
| R-UI-S11.01 | Reject dialog: 4 radio reasons + free-text note, Reject disabled until a reason is picked | partial | `ReasonDialog` exists; radio group likely native, button-disable-until-reason needs a check |
| R-UI-S12.01 | View only: lock banner "You can view this proposal... Only the stores officer for {depot} can decide", fields read-only, Approve disabled, "Send a comment" | done | rights enforced server-side (S6.17), `comments` endpoint (S6.11) |
| R-UI-S13.01 | Weekly run failed: red banner naming the failed step + cause, failed step card red, later steps "Not started", Retry from {step} / Use last week's forecast | partial | failure surfacing done; "Retry from {step}" now wired end to end (`RunCreateRequest.run_id` -> resume from the failed step, `RetryRunButton`, commit `6713940`) and manually verified against the live server; "Use last week's forecast" (skip Forecaster, reuse prior output) has no backend support yet - button disabled with a tooltip, real gap for P6/P9 |

---

## R-HO — developer handoff Boards 1-6 (`developerhandoff/`)

### R-HO-01 Start here (roles, scope, stack)

| ID | Requirement | Status | Evidence |
|---|---|---|---|
| R-HO-01.01 | 4 roles with rights: Stores officer (decide own depot), Depot officer (view+comment), Controlling officer (approve policy, view all), Admin (sources/runs/audit) | done | `X-Role`/`X-Depot` rights (S6.17) |
| R-HO-01.02 | Phase 1 scope: 6-step weekly + nightly cover check, 10 screens/13 states, forecast+policy for 2,840 pairs, proposals with approve/change/reject/undo, Ask Bodham, no write-back | done | PLAN.md Stage 0-8 |
| R-HO-01.03 | Repo/module layout matches "Where everything lives" table exactly | done | `accelerators/sanchay/wayam_sanchay/`, `data/sanchay/`, etc. match |
| R-HO-01.04 | Stack: Python 3.11+/FastAPI/pydantic2/wayam_core/SQLite; pandas/numpy/statsmodels/scikit-learn/ruptures + lightgbm/shap; Next.js 15/React 19/TS/Tailwind4/SWR | done | `requirements.txt`, `web/package.json` |
| R-HO-01.05 | Definition of done: generator <2min, weekly run <10min on laptop CPU and pauses for officer, overall backtest ≥15pts above AAC with each pattern meeting its target, 10 screens/13 states at 1440x900 fed by live API, approve/change/reject/undo write a verifying audit event, pytest incl. one golden tape replay | partial | run time/pause/audit all done; **pattern accuracy targets not fully met**, see R-HO-04.09 below |

### R-HO-02 UI and UX

| ID | Requirement | Status | Evidence |
|---|---|---|---|
| R-HO-02.01 | Design tokens: Inter Tight only; title 30/34 600 -0.02em; section 15/20 600; body 13/18; small 12/16; table header 11/14 600 uppercase +0.04em; no monospace anywhere incl. PL numbers | partial | Inter Tight in use (STAGE-07.md); exact scale/no-monospace needs a grep + pixel audit (Phase P1) |
| R-HO-02.02 | Colour tokens: ink #16181D, body #5E6370, muted #7A7F8C, line #E8E8EC, strong line #D9D9E0, surface #F7F7F8, surface2 #EFEFF2, action #C9480A on #FFF0E6, pass #16A06A on #E7F6EF, fail #E5484D on #FDECEC, amber #B87400 on #FFF4DC, linked-tool violet #7C5CFF on #F1EDFF | partial | some tokens in use per STAGE-07.md; full token audit + migration is Phase P1's job |
| R-HO-02.03 | Layout: sidebar 232px, top bar 48px, content padding 28/40/32/40; cards 1px line radius 12; table header 36px on surface2; rows 44-52px; chips radius 999 padding 3x8 11px 600 | missing (unverified) | not yet pixel-audited; Phase P1/P3 |
| R-HO-02.04 | Controls: primary button gradient #E8680F→#B53E07 radius 8 height 28-36; secondary 1px strong line; dark ink; text link action 600; every select/dialog/date/checkbox is a custom component, no native browser controls | missing | **known gap**: native Select/Checkbox/Radio/Toast in use (STAGE-07.md); Phase P8 |
| R-HO-02.05 | Screens table: 10 screens with exact slug/reads/what-it-must-do (see per-screen R-UI rows above) | done | matches R-UI-01..10 |
| R-HO-02.06 | Proposals list + Audit log reuse shell components, no new design | done | per STAGE-07.md |
| R-HO-02.07 | 13-state table (trigger + what changes), one row each | see R-UI-S01..S13 | |
| R-HO-02.08 | Interaction rules: Indian grouping money/thousands separators, PL "3010 2217" 4+4, days-of-cover colour (red<30/amber30-59/ink), proposed-AAC colour (red>+10%/green<-10%), confidence chip never hidden, range always next to a forecast, reason lines always link to source | missing | **known gap**, logged STAGE-07.md: "money format is raw Indian grouping, not lakh/crore words"; Phase P8 |
| R-HO-02.09 | Interaction rules (cont.): tables keep sort/filter in URL; search 250ms debounce matches PL w/ or w/o spaces; dialogs trap focus/close on Esc/return focus; decision panel autosaves draft on blur; undo 30min; weekly run polls every 2s while running; keyboard / J K Enter | partial | search debounce + URL filters done (R-UI-03.06/07); dialog focus trap, decision autosave, run polling, full keyboard all logged gaps, Phase P8 |
| R-HO-02.10 | Components to build: AppShell/Sidebar/DataTable reuse; ForecastChart/Sparkline/CoverBar/AccuracyBar/StatCard/Chip/Banner/OptionTiles/DecisionPanel/ConfirmDialog/ReasonDialog/Toast/StepCards/LiveLog/BodhamPanel new; Select/Combobox/SegmentedTabs/Checkbox/Radio "new if missing" | partial | all "New" components built per S7.02; Select/Combobox/Checkbox/Radio still native, not custom — **known gap**, Phase P8 |
| R-HO-02.11 | Frontend acceptance: hero-number grep clean; 1440x900 within 4px of artboard; all 13 states reachable by `?state=` flag; no layout shift on load; tab order follows reading order, visible focus ring everywhere | partial | hero-grep clean (S8.08); `?state=` flags done (S6.18); 4px pixel audit and full focus-ring audit are this phase's job (P4/P8) |

### R-HO-03 Backend

| ID | Requirement | Status | Evidence |
|---|---|---|---|
| R-HO-03.01 | Module layout matches file table (`_init_.py`, `analysis.py`, `models.py`, `policy.py`, `planner.py`, `workflow.py`, `store.py`, `ask.py`, `api.py`) | done | `accelerators/sanchay/wayam_sanchay/` |
| R-HO-03.02 | 6 workflow steps in order with documented input/output/fail condition: data_intake, demand_profiler, forecaster, stock_policy, cover_monitor, recoupment_planner | done | S5R.05 restored the 6-step chain |
| R-HO-03.03 | `nightly_cover_check` = data_intake + cover_monitor + recoupment_planner, reusing last forecast | done | per PLAN.md S5.15/DECISIONS.md |
| R-HO-03.04 | Every step calls `ctx.log` with the sentences the live log shows; retry from a failed step reuses prior steps' saved outputs | partial | `ctx.log` calls done; "retry from failed step" resume semantics need a check against core's actual capability (see R-UI-S13.01) |
| R-HO-03.05 | 14 tables (`sanchay_depot` .. `sanchay_extract_log`) with the documented keys/columns | done | `store.py` |
| R-HO-03.06 | Formulas implemented exactly: daily_rate, days_of_cover, safety_stock, reorder_point, aac_proposed, net_need, demand_qty, surplus_at_donor, transfer_qty | done | S5.01-S5.09, hand-worked tests |
| R-HO-03.07 | 19+ API endpoints exactly as listed (runs/snapshot/home/exceptions/items/items detail/reviewed/proposals/decide/undo/comments/depots/accuracy/policy x4/sources x3/ask) | done | S6.01-S6.16 |
| R-HO-03.08 | Core passthrough unchanged: `/runs`, `/runs/{id}`, `/audit`, `/audit/verify` present | partial | present per S6.19; `/runs/{id}/resume`, `/inbox`, `/inbox/{id}/decide`, `/cost` logged as an accepted gap (CONTRACT-GAPS.md) |
| R-HO-03.09 | Rights and audit: role/depot from request header behind one function; every decision/policy-change/extract/undo calls `ctx.audit`; read-only enforced in API not just screen | done | S6.17 |
| R-HO-03.10 | Backend acceptance: all view endpoints <300ms on full data set, nothing forecasts inside a request; full weekly run <10min on 4-core laptop, nightly <1min; run cost <$0.50 with LLM on, $0 with LLM off; `rm -rf var/wayam.db` + generate rebuilds every screen; tests cover each formula/pattern-labels/fail-rule/retry/decide-undo/rights/audit chain | partial | timing/cost-off/fresh-rebuild all verified (S6.20, S8.09); "$0.50 cap with LLM on" has no cost-tracking concept to measure against (CONTRACT-GAPS.md, logged open) |

### R-HO-04 Models

| ID | Requirement | Status | Evidence |
|---|---|---|---|
| R-HO-04.01 | Pipeline: Clean → Label → Forecast → Score → Explain, 5 steps | done | `analysis.py`/`models.py` |
| R-HO-04.02 | Pattern label: Syntetos-Boylan ADI/CV2 (Lumpy when ADI>1.32 or CV2>0.49), else Seasonal when STL strength >0.30, else Steady; New <6mo history; label accuracy ≥92% vs groundtruth | done | S3.07, 92.2% measured |
| R-HO-04.03 | Level shift: ruptures PELT on last 26 weeks, deseasonalized | done | S3.08, hero +21% at 6wk |
| R-HO-04.04 | 4 forecasters: Steady = damped-trend ETS (statsmodels) vs SES by AICc; Seasonal = one global LightGBM quantile model (lags 1/2/3/6/12, rolling mean 3/12, month, monsoon flag, fleet/overhaul/family/criticality/depot) + SARIMA challenger, better backtest wins per pair; Lumpy = Croston-SBC + TSB, better backtest wins per pair; New = weighted-similarity analog borrow (same use 0.4, same depot/fleet 0.3, same vendor group 0.15, TF-IDF text 0.15) | done | S4.01-S4.07, S4R.05-S4R.19 |
| R-HO-04.05 | One trained model only: Seasonal global LightGBM, ~18k rows, split train 1-24/validate 25-30/backtest 31-36 by time never random, 400 trees/lr 0.05/31 leaves/min 20/feature fraction 0.8, 3 quantile models (0.1/0.5/0.9) sorted so low≤high, <1min training, grouped SHAP drivers summing to 100 | done | S4.06/S4.12, `seasonal_global.py` |
| R-HO-04.06 | No language model fine-tuning; Bodham/reasons use a hosted LLM through `ctx.llm` only to phrase already-computed figures, with a written fallback when no key is set | done | S8.01, `ask.py` |
| R-HO-04.07 | Backtest: rolling origin over last 12 months, Lumpy scored on 3-month totals; accuracy = 1 - WAPE; range = split conformal (Steady/Lumpy/New) or widened quantile band (Seasonal, 80% coverage target); confidence High≥80%/Medium 60-79%/Low<60%, New capped Medium | done | S4.08-S4.11, S5R.07 fixed coverage bugs |
| R-HO-04.08 | Forecasts never negative, rounded to whole units after range computed; seeded for determinism; a pair whose model errors falls back to 6-month mean and is labelled Low confidence, counted in step output | done | S4.13 |
| R-HO-04.09 | Targets on generated data, final backtest window: Steady ≥91% (actual ~80-91% range across passes), Seasonal ≥87% (actual 74.6%), Lumpy ≥72% (actual low, see STAGE-04.md), New ≥64% (actual 28.5% last full measure), overall ≥86% vs ~71% AAC; range coverage 78-84%; bias <3% | conflict | **not met** — real ML result, not a build defect; STAGE-04.md/DECISIONS.md log every pattern's actual-vs-target with the reasoning (S4R.23's per-pattern decision rule: Steady accepted near ceiling, Seasonal/Lumpy/New ceiling itself is below target on this synthetic data). Default in use: ship with logged gap, do not fudge, see Phase P7 |

### R-HO-05 Synthetic data

| ID | Requirement | Status | Evidence |
|---|---|---|---|
| R-HO-05.01 | Deterministic: fixed seed 73, as_of Monday 7 Dec 2026 02:10 IST | done | S2.01 |
| R-HO-05.02 | Size: 12 depots, 260 PL numbers/12 families, 2,840 pairs, 36 months history, ~1.2M iMMS issues, ~640k UDM rows, 9,410 IREPS orders, 180 vendors | done | S2.02-S2.14 |
| R-HO-05.03 | Files match the 18-file table exactly (depots.csv .. groundtruth_events.csv) with documented columns | done | S2.x |
| R-HO-05.04 | Demand generation formulas: Steady/Seasonal `level×season×fleet×overhaul×shift`, Poisson/NB draw; Lumpy Bernoulli(p)+lognormal lot; New borrows analog ×0.8-1.2; 9% of pairs get one level shift -30%..+40%; AAC-on-record lags (mean of 3yr, typed once a year) | partial (1 item logged) | formulas built as specified **except** the >=30-mean draw uses Gaussian jitter not Poisson/NB — logged, not changed (DECISIONS.md S5R.00 item 7; gated on "GENERATOR: POISSON APPROVED", not present this round, see Phase P7) |
| R-HO-05.05 | Stock simulated month by month; ~4% stockout rate; orders raised by an old reorder-at-AAC rule; 25 vendors unreliable (late >40% of orders); surplus planted at depots D/H/K; unit rates Rs 4-48,000 | done | S2.11, S2.12 |
| R-HO-05.06 | 9 planted cases produce exactly the documented figures: Hero shortage (brake block, +22% shift, 820/14,400/4,000 late), Exception queue (exactly 14: 3/5/4/2), Lumpy low confidence (wear plate, 7 issues/24mo), New item (air brake hose, 2mo old, analog PL 3060 7702), Late vendor (1042 +24 others), Transfers (D→A 900, H→A 240, K→C 400), Empty extract (UDM Wagon depot F), Stale extract (iMMS 2 days old), First use (no files) | done | S5R.01 (true-parameter 14-exception check enforced as a hard failure), S2.16 |
| R-HO-05.07 | Generator self-checks: row counts within 2%, stock never negative, receipts never exceed orders by >5%, pattern mix 1420/760/540/120, hero reproduces, exactly 14 true-parameter exceptions, SUMMARY.md written | done | S2.20, S5R.01 |
| R-HO-05.08 | When real CRIS data arrives, only `data_intake`'s mapping layer changes; backtest must be re-run on real history before showing any accuracy figure to CRIS; keep the generator as the regression suite | done (documented default) | logged in `docs/sanchay/handoff/SPEC.md` / CORE_SHIM.md intent; not yet exercised (no real data available) |

### R-HO-06 Build order, tests, open points

| ID | Requirement | Status | Evidence |
|---|---|---|---|
| R-HO-06.01 | 8 build stages in order (Scaffold→Data generator→Intake/profiler→Forecaster→Policy/cover/planner→API views→Screens→Bodham/hardening/tape), each with a "done when" | done | PLAN.md Stages 0-8 all closed except the two open final-gate items |
| R-HO-06.02 | 4 commands a new developer runs: `pip install -e core -e accelerators/purti -e accelerators/sankalp -e accelerators/sanchay`; `python data/sanchay/generate.py`; `uvicorn api.main:app --port 8000` then `POST /sanchay/runs?sync=true`; `cd web && npm install && npm run dev` | partial | commands work; port in use is 8010 not 8000 (local convention), logged; re-verify end to end in Phase P9's fresh-clone test |
| R-HO-06.03 | 8 test layers (Generator/Analysis/Models/Policy and planner/Workflow/API/Golden tape/Screens) each with a named test file | done | `tests/sanchay/test_*.py` (56 files), `tests/golden/sanchay/weekly_run.json`, `web/e2e/sanchay.spec.ts` |
| R-HO-06.04 | Working rules: branch named `sanchay`-prefixed, small commits one stage per PR, never change `wayam_core`, no number typed into a screen, no Wayam/synthetic/demo/sample/mock in interface, no en/em dashes in copy, no monospace/native controls, dependency additions need asking | partial | branch/commit/no-core-change/no-mock-words/no-hardcode rules followed; monospace/native-control rule is the known Phase P8 gap; en/em dash audit not yet run (Phase P4/P8) |
| R-HO-06.05 | 8 open points, each with a stated default: product names from config; item family = wagon/wagon spares for first showing; CRIS sample extracts unknown, build on generated data; AAC/cover rules taken from public instructions, kept correctable in policy.json; Paper screen figures are illustrations, API/formula wins; depot/run-time/largest-misses figures are API output not hand-filled; policy approval = controlling officer single approval; audit log has no custom design, reuse shell | done (defaults logged) | matches `docs/sanchay/handoff/SPEC.md` and DECISIONS.md's running "open points" log |

---

## R-AG — agent graph (`agentgraph/`), 6 agents / 40 nodes / 4 branches

| ID | Requirement | Status | Evidence |
|---|---|---|---|
| R-AG-01.01 | Agent 01 Data Intake: 6 nodes (Weekly trigger, iMMS, UDM, IREPS, Fleet and schedules, Item and depot model) | done | `data_intake` step reads the 3 extracts + fleet/overhaul into one model |
| R-AG-02.01 | Agent 02 Demand Profiler: 6 nodes (Clean history, Fill stockout gaps, Classify demand, Criticality, Item profile) — note: graph shows 5 named + the agent header, confirm exact count against image when building the Weekly run step-card copy | done | `demand_profiler` step: S3.03-S3.07 |
| R-AG-03.01 | Agent 03 Forecaster: branch "Enough history?" (no → Analog item), branch "Steady demand?" (yes → stop/no further branch shown, no → Seasonal model), Backtest, Forecast with range, Forecast store, Intermittent model (Lumpy) | done | `forecaster` step: S4.01-S4.14, branching logic matches pattern dispatch |
| R-AG-03.02 | Branch 1 "Enough history?" — New pairs route to Analog item node | done | `forecast_new()` |
| R-AG-03.03 | Branch 2 "Steady demand?" — Steady pairs skip the Seasonal/Intermittent model nodes | done | pattern dispatch in `forecaster` |
| R-AG-04.01 | Agent 04 Stock Policy: 5 nodes (Lead time from Purti, Service level, Safety stock, Reorder point and max, Proposed AAC) + 3 info cards (AAC/Buffer/Review: "Today vs with Sanchay") | done | `stock_policy` step: S5.01-S5.09, Purti integration S5.11 |
| R-AG-04.02 | "Today vs with Sanchay" card content: AAC today=3yr average vs with-Sanchay=forecast+fleet+schedule; Buffer today=fixed share by category vs with-Sanchay=sized to real demand/lead-time swing; Review today=once a year vs with-Sanchay=weekly, moved items only | done | matches policy.json fields + weekly cadence |
| R-AG-05.01 | Agent 05 Cover Monitor: 7 nodes (Daily stock position, Dues and pipeline, Days of cover, branch "Below reorder point?", Surplus elsewhere, Raise exception, Exception queue) | done | `cover_monitor` step: S5R.05 split back out as its own step |
| R-AG-05.02 | Branch 3 "Below reorder point?" — no → loop back (checked again tomorrow); yes → Surplus elsewhere → Raise exception | done | `is_exception` + `surplus_at_donor` logic |
| R-AG-06.01 | Agent 06 Recoupment Planner: 7 nodes (Net requirement, Quantity and timing, branch "Transfer possible?", Demand proposal, Sankalp scenarios, Officer approval, iMMS draft demand, Transfer proposal, Outcome tracker) | done | `recoupment_planner` step: S5.12-S5.16 |
| R-AG-06.02 | Branch 4 "Transfer possible?" — yes → Transfer proposal node; no → Demand proposal node only | done | planner's transfer/demand split logic |
| R-AG-item-card.01 | Example item card (composition brake block, one wagon depot): Demand/Policy/Cover today 3-column summary + "AAC on record against proposed" reasoned diff + full proposal sentence + sourced bullet list | done | matches `GET /sanchay/items/{pl}/{depot}` + `GET /sanchay/proposals/{id}` content |
| R-AG-runtime.01 | "How Sanchay runs": connectors read nightly extracts only (never live tables); one model per item/depot chosen by backtest, refit weekly; guardrails — nothing ordered/moved without officer approval, phase 1 writes nothing back, phase 2 creates a draft iMMS demand for the officer to submit, a weak-backtest forecast shows as low confidence not hidden | done | matches Section 1.2/CONTRACT-GAPS.md's phase-1 read-only stance |
| R-AG-runtime.02 | Weekly run screen shows all 6 agents/steps running, logging, and visible with counts/durations (not just 5 generic step cards) | done | `ref/07` 6 step cards match the 6 agents 1:1 |

---

## R-SD — system design prompts (`systemdesignprompt/`), architecture rules only

Per the plan's conflict rule: Prompts 1-2 (dashboard shell/sidebar) and most of
Prompt 4 (Michroma/Geist fonts, fleet-dashboard palette) describe the dark
automotive `/command-center` route and do **not** apply to Sanchay, which
stays light per `ref/` + Board 2 (R-HO-02.01/02.02 above are the governing
values). Only the architecture/engineering discipline below carries over.

| ID | Requirement | Status | Evidence |
|---|---|---|---|
| R-SD-03.01 | 2-tier token architecture: Tier 1 reference tokens (raw palette/scale), Tier 2 semantic tokens (page/surface/text/icon/stroke/action/feedback) that reference Tier 1; components consume Tier 2 only, never Tier 1 or raw hex | done | `web/src/app/globals.css` — `:root` block defines `--ref-*` raw palette (tier 1); `@theme` block defines `--color-*` semantic tokens as `var(--ref-*)` (tier 2); components only ever reference `--color-*` / `bg-*`/`text-*` utilities |
| R-SD-03.02 | Tailwind integration: semantic tokens exposed as Tailwind theme extensions / utility classes, not inline styles or arbitrary values (`text-[#...]`) | done | Tailwind v4 `@theme` vars auto-generate `bg-ink`/`text-action`/etc utilities; grep for `#[0-9a-f]{3,6}` and bracket hex under `web/src/` (excl. `command-center/`) returns zero |
| R-SD-04.01 | Typography: a defined type scale with named semantic roles (page title, section title, body, small, table header), applied via classes not ad hoc font-size | done | `web/src/app/globals.css` `@utility ts-title/ts-section/ts-body/ts-small/ts-table-header`; all 33 Sanchay screens/components migrated off `text-[13px]` etc in commit f34dea1 |
| R-SD-05.01 | Central icon registry: one file mapping semantic names to Font Awesome (or equivalent) icon components, `AppIcon` primitive taking a semantic name, `IconButton` wrapping it with consistent sizing/padding/hit area | done | `web/src/components/ui/icons.tsx` (registry + `AppIcon`), `web/src/components/ui/IconButton.tsx` |
| R-SD-05.02 | Icon sizing/colour tokens follow the same Tier 2 semantic system as text (primary/secondary/tertiary/quaternary/on-color), not literal pixel values or hex per icon | done | all icon tiles use `--color-*`/`text-*`/`bg-*` semantic utilities (e.g. `source-tile-imms`, `text-violet`), no literal hex passed to any icon |
| R-SD-05.03 | Accessibility: every icon-only control has an accessible label; icons are never the sole means of conveying state (colour/text always paired) | partial | `IconButton` enforces a required `label` prop (bell wired); a full audit of every remaining icon-only control (dialog close buttons etc.) is Phase P8 |
| R-SD-05.04 | Tooltip behaviour: icon-only buttons show a tooltip on hover/focus naming the action | done | `IconButton` sets `title`=`aria-label` as the native hover/focus tooltip |
| R-SD-05.05 | No emoji mixed with the icon system; icons used purposefully, not decoratively on every row | done (so far) | current screens use text-first rows with icons only where the reference shows them (step cards, source cards); keep this discipline through P2/P4 |
| R-SD-general.01 | No hardcoded values in components: colours, spacing, radii, font sizes all come from tokens; a grep for raw hex / arbitrary Tailwind values in `web/src/screens/sanchay` and `web/src/components` must find nothing once P1 lands | done | grep for hex colors and the 5 arbitrary type-scale bracket patterns under `web/src/` excl. `command-center/` returns zero matches; `tabular-nums` applied globally via body rule |
| R-SD-general.02 | Motion: transitions restrained, 150-250ms, used for state changes (dialog open/close, skeleton-to-content), not decorative animation | partial | dialogs/skeletons exist; explicit duration-token audit not yet done, Phase P1/P8 |

---

## Summary (counts, re-tally after each phase)

As of this audit (P0, before any Stage-09 code changes):

- R-UI: 73 rows — 46 done, 21 partial, 6 missing, 0 conflict
- R-HO: 34 rows — 20 done, 10 partial, 1 missing, 2 conflict/doc-only-default (treated as done-with-logged-default)
- R-AG: 12 rows — 12 done
- R-SD: 10 rows — 1 done, 4 partial, 5 missing

The `partial`/`missing` rows above are exactly the Phase P1-P9 backlog; nothing
in Section 3 of the plan is invented beyond what this ledger already shows as
open. The two largest clusters are: (1) custom controls / design-token
architecture (R-HO-02.04/02.10, R-SD-*) — Phases P1/P2/P8; (2) live
interaction behaviour (run polling, focus trap, decision autosave, full
keyboard nav) — Phase P8. The one real, not-fudgeable gap is R-HO-04.09
(pattern accuracy targets), carried into Phase P7 per the plan.
