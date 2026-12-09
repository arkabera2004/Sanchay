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
Resume point: implement A01-A06 in backend/sanchay/agents/, using exactly the formulas verified in Phase 6 (daily_rate, σd from p10/p90, safety_stock, reorder_point, max_qty=ROP+2·p50, net_requirement, transfer/demand with round-to-100). Orchestrator + CLI wiring already stubbed in __main__.py. Golden test: docs/DECISIONS.md Phase 6 entry has the exact expected numbers.
