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
**Phase B — Visible fixes:** [ ] B1 item panel overflow [ ] B2 shared ExceptionQueue component [ ] B3 DepotMap tooltip/legend/share-coloring/click-filter [ ] B4 run idempotency (superseded status) [ ] B5 agent runs list (last 10)
**Phase C — Backend completeness:** [ ] C1 PATCH /exceptions/{id} [ ] C2 officer identity (X-Officer) [ ] C3 proposal Change qty/land_by [ ] C4 GET /audit [ ] C5 GET /sources [ ] C6 GET /outcomes [ ] C7 CSV exports [ ] C8 draft-demand endpoint [ ] C9 scheduler (off by default) [ ] C10 GET /settings [ ] C11 consistent error shape [ ] C12 Bodham robustness + mocked LLM test
**Phase D — Frontend completeness:** [ ] D1 toasts [ ] D2 officer selector [ ] D3 Proposals page overhaul [ ] D4 Exceptions status/assignee/bulk/CSV [ ] D5 Sources drawer [ ] D6 Item detail depot switcher + chart [ ] D7 Forecasts filters+accuracy [ ] D8 Policy today-vs-Sanchay deltas [ ] D9 Agent runs lanes+connectors [ ] D10 Bodham chips+suggestions [ ] D11 Settings page real [ ] D12 table sorting [ ] D13 responsive pass [ ] D14 axe accessibility
**Phase E — QA/handoff:** [ ] E1 Playwright flow tests [ ] E2 refresh screenshots + mobile [ ] E3 docs/TESTING.md + README [ ] E4 final gate
