# Versions

Checkpoint tags on `sanchay/demo-ready`, one per completed demo-
readiness phase (D0-D10), plus any `checkpoint/before-<name>` tag made
right before a risky change (a data generator edit, for example).
Never moved or force-pushed once created.

| Tag | Date | Branch | What it contains | How to restore |
|---|---|---|---|---|
| `checkpoint/demo-d1` | 2026-12-28 | `sanchay/demo-ready` | D0 (disk freed 2.7GiB->32GiB) + D1 (`demo_reset.sh`/`demo_start.sh`/`demo_stop.sh`, both verified end to end) + X1/X2/X3 (accuracy floored at 0%, impact/accuracy consistency confirmed, policy.json drift fixed) + V1-V3 (commit-msg/pre-push hooks installed and enabled) | `git checkout checkpoint/demo-d1 && scripts/demo_reset.sh` |
| `checkpoint/demo-d2` | 2026-12-28 | `sanchay/demo-ready` | D2 (`scripts/api_smoke.py` exercising all 36 routes, `docs/sanchay/demo/API-SMOKE.md` - 36/36 ok) + two real bugs found and fixed along the way: `/sanchay/items`' `sort` silently ignored an unknown column instead of 422ing, and `/analytics/consumption`'s p95 regressed past 300ms from building a Pydantic row for every one of ~1,300 movers just to slice to 20 | `git checkout checkpoint/demo-d2 && scripts/demo_reset.sh` |
| `checkpoint/demo-d3` | 2026-12-28 | `sanchay/demo-ready` | D3 (`web/scripts/button_audit.mjs` full run - 1382 controls across 31 routes, `docs/sanchay/demo/BUTTON-AUDIT.md`, 2 FAILs both traced and explained in DECISIONS.md, neither a dead control) + real bugs found and fixed along the way: `demo_start.sh` never restarted a stale frontend process even after a rebuild; the Weekly-run Retry button always 500'd ("no such table: runs" - the retry lookup used the wrong SQLite connection); `button_audit.mjs` itself was re-clicking the AppShell-global "Run now" button once per route, triggering several concurrent real weekly runs | `git checkout checkpoint/demo-d3 && scripts/demo_reset.sh` |
| `checkpoint/demo-d4` | 2026-12-28 | `sanchay/demo-ready` | D4 (full `npx playwright test` suite - 67 passed, 2 skipped for an exhausted WD-A pending pool, 0 failed) + new deterministic coverage for Change-and-approve, the real Weekly-run Retry mechanism, and Data sources' Run extract now + real bugs found and fixed: `role-switch.spec.ts` reading `.card` text before the page had actually painted (empty-string flake); the new Change-and-approve test hardcoding a quantity that could violate an item's pack-size rule; Stock policy's change history rendering a raw internal action string and a raw ISO timestamp instead of human-readable text | `git checkout checkpoint/demo-d4 && scripts/demo_reset.sh` |

| `analytics-v2-20261229` | 2026-12-29 | `sanchay/analytics-v2` | Analytics UI v2 - the 4 requested changes (PR #53, open, not merged): U1 replaced the untidy multi-line "Monthly issues by family" chart with a single/dual-line chart + sortable "Families at a glance" table; U2 added a search box, filter chips, and sticky positioning to the shared filter bar (q= search wired end-to-end for Consumption trends' movers table); U3 added hover + keyboard tooltips to every chart type (Bar, StackedBar, Donut, Heatmap); U4 fixed Decisions and impact showing a completely blank page on fresh data, replacing it with real stat cards and a compact decisions summary, and capped bar width at 40px everywhere so a single bar never stretches across its card. See `docs/sanchay/analytics/v2/REPORT.md` for before/after screenshots and an honest account of what's done vs not (q= search is one table, not all; 3 small tables aren't sortable; no rows-per-page selector) | `git checkout analytics-v2-20261229` (this tag doesn't reset demo data - it's a UI-only change) |

## How to go back

- **Look at an old version** (read-only, detached HEAD): `git checkout <tag>`
- **Undo one commit safely** (never on a shared branch's history): `git revert <sha>` - never `git reset` on `sanchay/demo-ready` or any pushed branch.
- **Restore the demo data for any version**: `git checkout <tag> && scripts/demo_reset.sh` - the scripts and the code they exercise come from that tag, and `demo_reset.sh` regenerates `var/` from scratch (seed 73), so the data always matches that tag's code.

This file gets one more row, and one more commit, every time a new
`checkpoint/*` tag is created.
