# Analytics pages — report

## Q4: visual consistency check (vs ref 08 Forecast accuracy)

`web/scripts/side_by_side.mjs` builds one `<page>-vs-accuracy.png` per
analytics page in `docs/sanchay/analytics/compare/` — the reference
screenshot and the analytics page's own screenshot placed side by side via
a plain HTML page screenshotted with Playwright (no new npm dependency for
image composition). Run: `node scripts/side_by_side.mjs` (from `web/`,
after `screenshot_sweep.mjs` has captured both sets of PNGs).

Checked all 6 comparisons (`docs/sanchay/analytics/compare/*.png`) against
`docs/sanchay/reference/compare/08-accuracy-ours.png`:

| Aspect | Finding |
|---|---|
| Shell (sidebar, top bar, logo, officer footer) | Identical — same `AppShell`/`Sidebar` components |
| Title/subtitle typography | Matches (`ts-title`, `text-body`) |
| Stat card style (padding, label/value/subtext) | Matches — same `StatCard` component |
| Chart card style (`card p-5`, `ts-section font-semibold` heading) | Matches |
| Table header style (uppercase, muted, left-aligned) | Matches — same `ts-table-header text-muted text-left` classes confirmed in `Accuracy.tsx`'s own "By demand pattern" table |
| Colour tokens | Matches — only `--color-action/pass/fail/amber/violet` used, no new colours |
| Filter placement | **Reasoned difference, not drift**: the reference's one `WeeksFilter` sits inline with the title row; the analytics pages' 4-filter `AnalyticsFilterBar` is its own row below the title, since 4 dropdowns don't fit inline at 1440px the way 1 does |
| Chart legend placement | **Reasoned difference, not drift**: the reference's 2-series legend sits inline with its chart's own `<h2>`; the shared `LineChart`/`StackedBar` primitives render their legend as their own row above the chart, since they must generalise to N series (A3's family chart has 12) |

No spacing, font-size, card-style or table-header drift found — both
reasoned differences are a consequence of handling more filters/series
than the reference page, not an inconsistency.

## What was built (Prompt 2, F1–F10)

- 5 chart primitives (`LineChart`, `BarChart`, `StackedBar`, `Heatmap`,
  `Donut`) in `web/src/components/ui/charts/`, each accessible (`role="img"`
  + `aria-label` + an `sr-only` data table fallback) and reading a
  serializable `valueFormat` flag instead of a formatter function (a
  function prop can't cross the server/client component boundary - the
  real bug this surfaced is logged in the F4 commit).
- `ANALYTICS` sidebar group (6 pages) with a working active-nav-item state
  (previously no nav item highlighted anywhere in the app).
- Shared `AnalyticsFilterBar` (Depot/Family/Criticality/Period, URL-kept)
  and `ExportCsvButton`.
- All 6 pages (A1–A6), each with every section from `DESIGN.md`, a loading
  skeleton, an empty state, and an error state with Retry.

## Real bugs found and fixed while verifying (not just the feature build)

1. Function props (`formatY`/`formatValue`, and `Heatmap`'s `value`/
   `onCellClick` lookup functions) crashed every analytics page in
   production (`next start`) - server components can't pass functions to
   client components. Fixed with a serializable `valueFormat` string and,
   for `Heatmap`, plain `cells` data plus the component handling its own
   click-to-filter navigation internally.
2. Y-axis money labels were clipped at the SVG's left edge
   (`PAD_LEFT=52` too narrow for "Rs 432.1 crore").
3. A2's heatmap cells overflowed badly when showing a money-formatted
   value in a 56px cell - `Heatmap` now takes a separate short `label`
   for in-cell display, with the full value still in colour intensity and
   the screen-reader table.
4. A6's accuracy-difference column could render the literal `-0` for a
   near-zero float difference - the exact same bug Stage 09 P9 had
   already fixed once on the Accuracy screen; fixed here the same way
   (round first, "+0" when exactly zero).
5. (Q3) "Sanchay says buy more" used the fail/red tone - buying more
   prevents a shortage, it isn't a bad outcome; changed to neutral.
6. (Q2) The 6 analytics screenshots were Chrome-extension JPEGs saved
   with a `.png` extension, not real captures - replaced with Playwright
   PNGs and made repeatable via `screenshot_sweep.mjs`'s new
   `ANALYTICS_ONLY=1` flag.

## Open gaps

- A4/A5's DESIGN.md "scatter" and A5's "funnel" chart types aren't among
  the 5 built primitives - approximated with a 2-bar average comparison
  and a plain stat-flow respectively.
- A2's item rows have no `depot_code` (ABC/VED is item-level by design) -
  item links go to the Items search page unless a depot filter is active.

## Prompt 3: verification (V1-V8) — FINISH summary

### V1 - numbers cross-check (`CROSSCHECK.md`)

17/17 KPIs pass (CSV vs API vs screen, 0.5% tolerance), 2 understood
non-bug gaps documented inline (cleaning gap, display rounding).

### V2 - filter check (`FILTERCHECK.md`)

All 6 pages' key figures change under depot/family/criticality, alone
and combined; per-depot sums reconcile to the unfiltered total on every
depot-additive page. One real bug found and fixed: consumption's
criticality filter operated at the family level, not item level.

### V3 - Playwright e2e (`web/e2e/analytics.spec.ts`)

21/21 passing: per-page load with no console errors, sidebar links,
filters reflected in the URL (single + combined), CSV export (link +
a real request), ABC-VED heatmap cell click (filter + toggle off),
empty-filter state, the error boundary, axe accessibility on all 6
pages, keyboard reachability.

### V4 - rights check (`RIGHTSCHECK.md`)

No `depot_officer` role exists (per F0.6); verified the established
`stores_officer` + `X-Depot` pattern instead. All 6 GET endpoints and
their CSV exports pin that identity to its own depot. No gaps.

### V5 - performance (`PERFCHECK.md`)

All 6 endpoints p95 < 300ms (4.6ms-216.2ms, 100 requests each); all 6
pages load in 223ms-829ms on the production build, well under 2s.

### V6 - regression (`REGRESSION.md`)

tsc/eslint/build clean (one pre-existing, unrelated lint error ruled
out); baseline e2e suite 33 passed/3 skipped/0 failed; new analytics
suite 21/21; backend ruff clean; full pytest 343 passed/2 skipped/1
flaky-under-load (confirmed non-regression) in an isolated worktree.
One real bug found and fixed: the generator never wrote
`analytics_thresholds` into `policy.json`, breaking any fresh
checkout's analytics.

### V7 - fresh clone (`FRESHCLONE.md`)

Cloned fresh onto ports 8030/3030, followed the README's own setup
steps exactly. Weekly run paused at `recoupment_planner` as designed;
analytics rollup ran automatically and matched V1's figures exactly;
all 6 pages rendered real numbers with zero console/network errors.

### V8 - docs

README: documented the analytics pages, that rollup runs automatically
with no extra setup, and how to point a second frontend instance at a
non-default backend port via `web/.env.local` (the gap V7 hit).
`docs/sanchay/TESTING.md`: added an Analytics section (scripts, e2e
command, manual per-page checklist). This file: the sections above.

### Test counts

- Backend: 346 pytest tests, 343 passed / 2 skipped / 1 flaky-under-load
  (re-passes in isolation). `ruff check` clean.
- Frontend: `tsc --noEmit` clean, `eslint` clean (1 pre-existing,
  unrelated finding). Baseline e2e 33/3-skipped/0-failed. Analytics e2e
  21/21. Axe: 0 serious/critical violations across all 6 analytics pages
  plus the pre-existing 10.

### p95 per endpoint (ms, 100 requests)

inventory 96.3 · abc-ved 4.6 · consumption 171.3 · vendors 69.1 ·
orders 6.4 · impact 216.2 — all under the 300ms gate.

### Open gaps (carried over, nothing new from verification)

Same two listed above (scatter/funnel chart approximation, A2 item
rows have no depot_code) - verification found and fixed 2 real bugs
(consumption criticality filter, generator policy.json gap) rather than
surfacing new open design gaps.
