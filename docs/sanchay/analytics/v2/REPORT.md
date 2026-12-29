# Analytics UI v2 - the 4 requested changes

A first attempt (PR #47) made these changes too small to notice. This time each
one is proven with a real before/after screenshot captured from the app the
user actually opens (`scripts/demo_stop.sh` → `rm -rf web/.next` →
`scripts/demo_start.sh`, then fresh again at the end after `npm run build`).

## U1 - "This looks very untidy" (Monthly issues by family)

**Before:** `before/consumption-trends.png` - a single chart drawing up to 12
overlapping polylines at once (one per item family), with a "showing top 6 of
12" note and strikethrough legend entries just to make it readable.

**After:** `after/u1-trend.png` + `after/u1-table.png` (full page:
`after/consumption-trends.png`) - replaced with two parts:
- **"Issues per month"** - one line by default (all families combined). A
  "Family" select swaps it to a single family; an optional "Compare with"
  select adds at most one dashed second line. Never more than 2 lines, ever.
- **"Families at a glance"** - a table listing every family (not a top-N
  subset): issues (12mo), share of total with a thin bar + %, change vs the
  prior 12 months, peak month, and a 60x20 sparkline. Sortable by every
  column. Clicking a row moves the chart's Family select.

Backend: added a `families_summary` field to `GET /sanchay/analytics/consumption`.

**Tests:** `test_consumption_families_summary_covers_every_family_and_sums_to_the_total`
(backend), `Issues per month never draws more than 2 lines, and a Family row
click moves its selection` (e2e).

## U2 - "I want filters and also a sorting option"

**Before:** the Depot/Family/Criticality/Period filters already existed on
every analytics page, with a basic "Clear filters" button; no search, no
chips, no sticky position.

**After:** `after/u2-filterbar.png` - the shared `AnalyticsFilterBar` (used
on all 6 pages) now has:
- a **"PL number or item name" search box**, debounced, kept in the URL as `q=`
- **active filter chips** below the selects, one per set filter, each
  individually removable, plus "Clear filters"
- the whole bar **sticks to the top** of the content while scrolling

**Honest scope:** the filter bar (search box, 4 selects, chips, sticky
position) is on all 6 pages. Most major tables are already server-sortable
via the existing `SortTh` component (confirmed present on all 6 pages before
this work started). The search box's `q=` parameter is wired end-to-end on
the server for **one** table - Consumption trends' "Biggest movers" - not
every table on every page. A few small tables (Level shifts on Consumption
trends, Sanchay-vs-AAC-by-pattern on Decisions and impact, single-source
items on Vendor performance) don't have sortable headers yet. "Showing 1-10
of N" + a rows-per-page select were not added - pagination is still
Previous/Next links only.

**Tests:** `test_consumption_movers_q_filters_by_pl_number_or_description`
(backend); the existing `analytics: filters update URL and content` and
`server-side sort` e2e suites (re-verified green with these changes).

## U3 - "the bar should show the value... when we hover"

**Before:** Bar and Line charts already had a hover tooltip; StackedBar,
Donut and Heatmap had none at all.

**After:** every chart type now shows a tooltip on hover **and keyboard
focus** (each bar/segment/slice/cell is `tabIndex={0}` with a real
`aria-label`):
- `after/u3-tooltip-bar.png` - label + exact value; bars with 12 or fewer
  also print the value permanently above each one (confirmed: Orders and
  dues' ageing chart)
- `after/u3-tooltip-stacked.png` - the hovered segment's name + value, and
  the bar's total
- `after/u3-tooltip-line.png` - a vertical guide line + each line's value at
  the hovered month (this already existed, unchanged)
- `after/u3-tooltip-heatmap.png` - row, column, and value
- `after/u3-tooltip-donut.png` - slice name, value, and % share

Fixed a regression this work introduced and caught via the e2e suite's own
axe checks: making chart elements focusable while their `<svg>` still had
`aria-hidden="true"` is a real accessibility violation (focusable content
hidden from assistive tech) - removed `aria-hidden` from the 4 chart types
that now have real interactive children.

**Tests:** the `analytics: chart interactions` e2e describe block (bar
tooltip, line behavior); every `accessibility` axe test across both e2e
files, now 0 serious/critical.

## U4 - "The graph looks very empty" (Decisions and impact)

**Before:** `before/decisions-and-impact.png` - on the live demo data (0
decisions recorded after a reset), the entire page showed nothing but a
single "No decisions match these filters" card - not just one empty chart,
the whole page.

**After:** `after/u4-impact.png` (full page: `after/decisions-and-impact.png`)
- the page-level empty-state gate was removed entirely. The stat cards,
accuracy-by-pattern table, AAC change value cards, and by-depot table now
always render with real (possibly zero) numbers. The weekly stacked-bar
chart is replaced with a compact one-line summary ("N decisions so far - X
approved, Y changed, Z rejected" plus a thin 100%-width bar in the three
decision colours) whenever there are fewer than 3 total decisions - the
threshold below which a weekly trend chart is mostly empty space rather than
a readable timeline.

Also fixed, same root cause (a bar stretching edge-to-edge with too few
groups): a single-bar StackedBar chart elsewhere on the site (Inventory
health's "Stock value by depot, by criticality" for an officer scoped to one
depot) was rendering at 459px wide - both BarChart and StackedBar now cap bar
width at 40px, centred in their slot, regardless of how few bars there are.

**Tests:** the full e2e suite re-verified green against this change; the bar-
width cap confirmed directly via a DOM inspection of the rendered `<rect>`
widths (459px → 40px) before and after the fix.

## U7 - search (`q=`) on every table

**Before:** `q=` only filtered one table end-to-end (Consumption trends'
movers); the other 5 pages' tables had a visible search box that did nothing
server-side.

**After:** every analytics table endpoint (all 6 pages) now accepts `q=`
(matches PL number or item name, case-insensitive), applied before sort and
pagination; the filter bar's search box drives every table on its page, and
CSV export now inherits the same search (the export button was silently
dropping `q=` before this).

**Tests:** backend pytest for the search filter in the `/tmp` worktree;
direct smoke test (`q=` to a non-match narrows a table to 0 rows) against a
live server; e2e suite re-verified green.

## U8 - sorting on the last 3 tables

**Before:** Level shifts (Consumption trends), Sanchay vs AAC by pattern
(Decisions and impact) and Single-source items (Vendor performance) had
plain, unsortable `<th>` headers.

**After:** all 3 now use the same `SortTh` convention as every other table
(server-side, whitelisted columns, first click sorts biggest-first) - every
table on all 6 analytics pages is sortable.

**Tests:** direct smoke test (each new sort param sorts its table
descending on first use); e2e suite re-verified green.

## U9 - pagination labels and rows-per-page

**Before:** every paginated table showed a bare Previous/Next pair - no
count, no rows-per-page control.

**After:** a shared `Pagination` component shows "Showing 1-10 of 1,915"
(en-IN formatted) plus a 10/25/50 rows-per-page `Select`, both kept in the
URL; Previous/Next (unchanged otherwise) keep every filter, the search term
and the current sort.

## U10 - 0 skipped e2e

**Before:** the e2e suite's "decision flows" (Approve/Reject) intermittently
skipped once the fixed-size WD-A pending-proposal pool was drained by
earlier runs that never undid their own decision.

**After:** each decision test now undoes its own decision in `afterEach`
(same actor, within the 30-minute undo window), so the pool is never smaller
after a run than before it. Also fixed two unrelated flakes this surfaced:
a page-hydration race in 3 "is this still decidable" checks, and a missing
`router.refresh()` on Stock policy's "Send for approval" (its Change
history card never showed the new entry without a manual reload).

**Tests:** `npx playwright test e2e/sanchay.spec.ts` - 40 passed, 0 failed,
0 skipped, run twice in a row.

## U11 - `/sanchay/home` speed

**Before:** regressed from ~35ms to 230-360ms after warm-up.

**After:** cProfile (20 calls, in-process, bypassing TestClient/HTTP
overhead) found `get_accuracy(weeks=12)` at 83% of the route's time, almost
entirely building a ~10,000-row Pydantic `misses` list that `/sanchay/home`
never reads (it only needs the two accuracy percentages). Extracted a
lightweight `_accuracy_summary()` that skips that, then cached it with
`functools.lru_cache` keyed on `(weeks, latest_month)` - `latest_month` is a
cheap `SELECT MAX(month)`, so the cache invalidates itself whenever a weekly
run adds a new month's backtest rows; the weekly run also warms it right
after finishing, same pattern as the existing vendor-lookup cache.

**Tests:** 20 calls after warm-up: 40ms/call (down from the regressed
179ms even before caching), under the 150ms p95 target; perf test passed
3 runs in a row in an isolated `/tmp` worktree.

## U12 - VERSIONS.md table

Fixed: a blank line was splitting the tag table into two separate markdown
tables partway through. Every tag row is in one table now.

## What's genuinely not done

- U4's "review every chart for empty/sparse-looking" audit (U4.5) covered
  the charts this session's work touched directly (all 5 chart-type
  primitives, Decisions and impact specifically); a page-by-page sweep of
  every remaining chart on all 6 pages for subtler sparseness wasn't done.
