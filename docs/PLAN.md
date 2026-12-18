# Plan Checklist

**Phase 0 — Setup:** [x] clone and inspect [x] find and study Vakyam → DESIGN-REFERENCE.md [x] docs skeleton [x] .gitignore, README skeleton [x] scaffold `frontend/` [x] scaffold `backend/` (pyproject, ruff, pytest)

**Phase 1 — Color tokens:** [x] reference palette [x] semantic tokens [x] Tailwind utility exposure [x] token demo check (temporary, removed after)

**Phase 2 — Typography:** [x] load Michroma + Geist [x] type scale tokens [x] semantic type utilities [x] global base styles

**Phase 3 — Icons:** [x] Font Awesome setup [x] typed registry [x] AppIcon [x] IconButton [x] Tooltip

**Phase 4 — Shell:** [x] AppShell [x] SidebarItem [x] Sidebar + logo [x] routing for all screens (empty pages) [x] visual pass vs Vakyam

**Phase 5 — UI primitives:** [x] Button [x] Card [x] FilterChip [x] StatusBadge [x] MetricCard [x] DataTable [x] Panel/Drawer [x] Dropdown [x] Skeleton/EmptyState [x] IllustrativeDataBadge

**Phase 6 — Backend core:** [x] DB models [x] seed generator [x] golden example in seed [x] node decorator and run logging [x] Purti and Sankalp stubs

**Phase 7 — Agents:** [x] A01 + tests [x] A02 + tests [x] A03 models [x] A03 backtest and store + tests [x] A04 + tests [x] A05 + tests [x] A06 + tests [x] orchestrator + CLI [x] golden test passes

**Phase 8 — API:** [x] read endpoints [x] decision endpoint + audit [x] run endpoints [x] Bodham endpoint (LLM + fallback) [x] CORS and config [x] API tests

**Phase 9 — Screens:** [x] typed API client [x] Dashboard header + Cover Health [x] DepotMap [x] Exception queue + table [x] Item panel [x] Recent activity [x] Items + Item detail [x] Exceptions [x] Forecasts [x] Policy [x] Proposals + decisions [x] Agent runs graph [x] Ask Bodham [x] loading, empty and error states everywhere

**Phase 10 — Polish and QA:** [x] responsive pass [x] accessibility pass [x] hardcoded-colour/size/icon audit [x] second visual pass vs Vakyam [x] Playwright smoke test + screenshots [x] README [x] docs/ARCHITECTURE.md [x] final report

---

## Round 2 (post-Phase-10 fixes, retroactively logged)
[x] A06 net requirement subtracts dues [x] remove golden-test tuning (review_period_months + lot_size) [x] GET /items/{pl}/depots + worst-cover link [x] Dashboard Item panel [x] Exceptions chips/search/checkboxes/Officer [x] seed realism (Cover Health 85-92%, critical <5%) [x] % sign in Geist [x] smoke test asserts real data

## Round 3 — finish backend + frontend, live in Chrome, atomic commits
**Phase A — Dev loop:** [ ] A1 scripts/dev.sh + reset-data.sh [ ] A2 turbopack.root [ ] A3 start live, open Chrome tab
**Phase B — Visible fixes:** [x] B1 item panel overflow [x] B2 shared ExceptionQueue component [x] B3 DepotMap tooltip/legend/share-coloring/click-filter [x] B4 run idempotency (superseded status) [x] B5 agent runs list (last 10)
**Phase C — Backend completeness:** [x] C1 PATCH /exceptions/{id} [x] C2 officer identity (X-Officer) [x] C3 proposal Change qty/land_by [x] C4 GET /audit [x] C5 GET /sources [x] C6 GET /outcomes [x] C7 CSV exports [x] C8 draft-demand endpoint [x] C9 scheduler (off by default) [x] C10 GET /settings [x] C11 consistent error shape [x] C12 Bodham robustness + mocked LLM test
**Phase D — Frontend completeness:** [x] D1 toasts [x] D2 officer selector [x] D3 Proposals page overhaul [x] D4 Exceptions status/assignee/bulk/CSV [x] D5 Sources drawer [x] D6 Item detail depot switcher + chart [x] D7 Forecasts filters+accuracy [x] D8 Policy today-vs-Sanchay deltas [x] D9 Agent runs lanes+connectors [x] D10 Bodham chips+suggestions [x] D11 Settings page real [x] D12 table sorting [x] D13 responsive pass [x] D14 axe accessibility
**Phase E — QA/handoff:** [x] E1 Playwright flow tests [x] E2 refresh screenshots + mobile [x] E3 docs/TESTING.md + README [x] E4 final gate

Post-Round-3: [x] real Wayam AI logo in sidebar (replaces abstract SanchayMark) + favicon

## Round 4 — Backend: real rules, real-data readiness, correct logic
[x] R1 rulebook.toml + GET /rules [x] R2 agents read the rule book [x] R3 ABC/D classification [x] R4 exception priority from real logic [x] R5 real data-quality detection (injected_fault, MAD z-score, stockout gaps) [x] R6 proper model selection (MASE/WAPE, rolling-origin backtest) [x] R7 12-month forecast horizon [x] R8 NPQ for demand proposals [x] R9 transfer donor margin [x] R10 data contract + importer [x] R11 real-world car-parts benchmark [x] R12 final gate

## Round 4 — Frontend: surface the new rules/data honestly
[x] F1 Wayam AI logo (file check) [x] F2 Rule book page [x] F3 rule-basis chips [x] F4 AssumptionBadge [x] F5 data-mode banner [x] F6 forecasts upgrade (12-month chart + model comparison) [x] F7 exceptions/proposals show new logic [x] F8 data import status [x] F9 benchmark page [x] F10 accessibility (landmark-unique, heading-order) [ ] F11 tests + handoff
