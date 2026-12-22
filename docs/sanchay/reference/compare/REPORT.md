# Visual compare report

Per-screen comparison of our build vs `ref/`, at 1440x900. One row per
difference found; fixed differences are struck through with the commit
that fixed them. Screens not yet listed haven't had their P4 pass.

## 00 - Shell template

Ours: `00-shell-ours.png` (Home, since the shell template itself has no
content pane). Ref: `00-shell-ref.png`.

| Element | Ref | Ours (before) | Fix |
|---|---|---|---|
| Sidebar "Stores" tag | Sentence case | Forced uppercase (reused `ts-table-header`) | P3 commit `1f6d49e` - dedicated `ts-small` class |
| Exceptions nav count | Amber | Plain muted | `1f6d49e` - `countTone: "amber"` |
| Weekly run nav badge | "Mon" | Empty | `1f6d49e` - static `badge` field |
| Nav counts (Items/Depots/Proposals) | `2,840` (comma) | `2840` (no separator) | `1f6d49e` - `toLocaleString("en-IN")` |
| Data-is-current card | Two-column label/value | Single line `Label: value` | `1f6d49e` |
| Top bar left slot | "Home" breadcrumb | Search box (misplaced) | `66f1e77` - moved search to sidebar, added `Breadcrumb` |
| Sidebar, below logo | Search box | Missing (was in top bar) | `66f1e77` |

Remaining known gaps (not this phase, logged in REQUIREMENTS.md):
- "Last extract" value format (ref: "Today 02:10"; ours: raw ISO-ish
  date) - date/number formatting is Phase P8.
- Exact logo glyph and nav icons are Font Awesome equivalents, not
  Paper's original art (paper-desktop MCP unreachable - DECISIONS.md).

## 02 - Exceptions

| Element | Ref | Ours (before) | Fix |
|---|---|---|---|
| Depot column | "Wagon depot A" | "WD-I" | `90aedd9` - `depotName()` |
| Why column | Rich per-row reason ("Issues up 22% in six weeks") | Generic "On-hand stock is 0 units today." for every row | Not fixed - this is a backend reason-generation quality gap (R-HO-03.*), not a screen wiring issue; logged for Phase P6/P7 |
| Depot filter + Export | Custom dropdown + Export button | Export present; depot filter not yet built, will be a native `<select>` collision with R-SD-05 custom-control rule | Deferred to Phase P8 (custom Select component), not duplicated here as a native select |

## 03 - Items

| Element | Ref | Ours (before) | Fix |
|---|---|---|---|
| Depot column | "Wagon depot A" | "WD-A" | `90aedd9` - `depotName()` |
| AAC columns | Plain numbers (no currency prefix) | "Rs 986" etc | Not changed - `formatMoney()` was a deliberate earlier-session choice (AAC is a rupee value in Indian Railways stores terminology); ref's mockup likely omits the prefix for brevity. Logged as reviewed, not a bug. |

## 06 - Depots

| Element | Ref | Ours (before) | Fix |
|---|---|---|---|
| Transfer opportunities From/To | "Wagon depot D" | "WD-B" | `f6d7443` - `depotName()` |
| Depot card background tint for "below reorder" cards | Light amber/cream tint on affected cards | Plain white for all cards | Not fixed this pass - cosmetic, low priority, logged for a future polish pass |

## 07 - Weekly run

| Element | Ref | Ours (before) | Fix |
|---|---|---|---|
| "Run now" | Starts a run | Crashed instantly: `data_intake() missing 2 required positional arguments` | `19e5bf0` - default `data_dir`/`as_of` in `POST /sanchay/runs` (see DECISIONS.md, this was a real bug, not a styling gap) |
| "Retry from {step}" button (S13 failed state) | Resumes the run | Static markup, no `onClick` | `6713940` - `RunCreateRequest.run_id` + `RetryRunButton` |
| "Use last week's forecast" button | Reuses prior forecast, skips Forecaster | No backend support | Left disabled with a tooltip; real feature work for Phase P6/P9 |

## 08 - Forecast accuracy

| Element | Ref | Ours (before) | Fix |
|---|---|---|---|
| Depot in "Largest misses" | "Wagon depot G" | "WD-G" | `90aedd9` - `depotName()` (already in file by the time this screen was screenshotted) |
| Accuracy % (86% vs our 77%), largest-miss magnitudes (ref's worst is -40%, ours include +9301%) | - | - | Not a UI issue - this is the model-quality gap Phase P7 exists to reconcile; not touched in P4 |
| "Last 12 weeks" control | Dropdown | Plain text | Deferred to Phase P8 (custom Select) |

## Proposals list

| Element | Ref | Ours (before) | Fix |
|---|---|---|---|
| Depot / transfer "from" columns | Full names | Raw codes | `90aedd9`/`6e6ed4d` - `depotName()` |

## 05 - Proposal review (observed while screenshotting, not fixed)

Proposal PR-0029 (PL 3010 9580, WD-I): "Demand Only" option prices at
Rs 17,46,18,342 (~17.46 crore) vs "Transfer + Demand"'s Rs 90,72,249 -
a ~19x gap. Could be real unit economics (full-price purchase of the
whole shortfall vs an internal transfer's logistics-only cost) or a
Sankalp pricing bug. Not investigated here - this is exactly the class
of number Phase P7 ("numbers reconciliation") exists to chase down
with real root-cause analysis, not a P4 screen-wiring issue. Flagging
so P7 has a second data point beyond the hero PR-0412.

## 01-home (re-check, Stage 09 P5)

| Element | Ref | Ours | Fix |
|---|---|---|---|
| Header status chips | 3 chips (below reorder/under 30/run finished) next to title | none | Fixed in aee98a4 |
| "Decide first" heading | red dot + "ranked by days left and criticality" subtitle | plain heading | Fixed in aee98a4 |
| Row tags | one priority tag per row | all tags stacked | Fixed in aee98a4 |
| Rank-0 row | amber tint + filled "Review proposal" button | same as other rows | Fixed in aee98a4 |
| Bottom link | split "N more" (muted) / "Open the exception queue" (action, right-aligned) | single combined sentence | Fixed in aee98a4 |
| By-depot panel | bar chart, "of items held" label, "N others" aggregate row | plain name+count list, top 5 | Fixed in aee98a4 (items_held added in 3fd8804) |
| Last extract date | "Today"/formatted date | raw ISO string | Fixed in 884dfbd |
| Run finished badge | present even while paused | always blank (ended_at null while paused) | Fixed in 5684a5e (core/ gap logged in CONTRACT-GAPS.md) |
| Row day counts (0 DAYS for every row) | ref shows illustrative 17/24/28/36 | real pipeline has items genuinely at 0 days of cover | Not a bug - real data, sort is correct (ascending days_left); ties into P7 exception-volume reconciliation, not a P5 visual defect |
| "N" avatar overlapping officer text at bottom-left | n/a | Next.js dev-mode indicator overlapping in dev server only | Not an app bug - confirm absent in production build during P9 |

## 02-exceptions

| Element | Ref | Ours | Fix |
|---|---|---|---|
| Open order date | "12 Jan" short form | raw ISO "2026-11-14" | Fixed in 5247ae1 |
| Depot filter dropdown + Export button | present, top-right of tabs row | missing | Logged as missing (R-UI-02.07), not implemented this pass - low-traffic control, deferred to P6/P8 if time allows |
| Pagination ("Showing N of M" / Next) | present | not visually confirmed in this viewport capture (345 rows, likely paginated below fold) | Spot-checked table scroll separately; logged, revisit in P9 link-crawl |
| On-hand = 0 for every visible exception row | ref shows realistic non-zero on-hand (820, 1120, ...) | first page (sorted ascending by days left) happens to be the 40/345 exceptions with on_hand = 0 (2.8% of all 2,840 pairs) | Checked directly: not a bug, just sort order surfacing genuine stockouts first - ref's mock numbers are illustrative, not a formula to match |

## 04-item-detail

| Element | Ref | Ours | Fix |
|---|---|---|---|
| Tab bar (Forecast/Stock policy/History/Sources) | present | missing entirely | Fixed - see P5.6 commit, full tabs with real data (Stock policy fields, GET /audit history, source attribution list) |
| Chart legend ("Actual"/"Forecast"/"Likely range"/"AAC on record") | present above chart | not shown (chart itself still renders actual/forecast/band) | Logged as missing, not fixed this pass - cosmetic legend only, chart semantics are correct |
| Open order | "4,000 - 18 Dec" short date | now matches after date-format fix | Fixed in 5247ae1 |

## 09-policy

| Element | Ref | Ours | Fix |
|---|---|---|---|
| "If this draft is applied" preview panel | shown at rest in the mockup | only appears after "Save as draft" is clicked (real preview, not illustrative) | Not a bug - ref's mockup shows a draft that already exists; ours correctly starts empty since no draft has been saved yet. Verified real preview renders correctly once triggered. |
| Change history | mock entries (2 Dec/11 Nov/28 Oct/14 Oct) | "No changes yet" | Not a bug - real empty state, no policy changes made yet in this run |

## 10-sources

| Element | Ref | Ours | Fix |
|---|---|---|---|
| Linked tools "Settings" label | present, action-colored | missing | Fixed (commit 0bef9d8) |
| Source card "Last extract" | formatted date | raw value / "Never" | Fixed this pass (formatExtractDate reused) |

## audit-log

No structural differences found against the shell/table conventions used elsewhere (ref/ has no dedicated Audit log mockup - reuses shell + table pattern per the brief). Screenshot taken before any audit-generating actions in that session; revisit with populated rows during P9 end-to-end pass.

## S01 - First use (Stage 09 P9 visual-completeness pass)

| Element | Ref | Ours (before) | Fix |
|---|---|---|---|
| Entire screen | Dedicated "Set up Sanchay" onboarding view: illustration card, 3 numbered step cards, CRIS requirements note | Home rendered the normal zeroed-out "Monday brief" dashboard - the dedicated onboarding screen didn't exist at all | Built `FirstUse()` in `Home.tsx`, triggered when `items_checked === 0 && depots_checked === 0` (commit `b701c1b`) |
| Illustration icon | Paper's original colourful crate/shelf art | Font Awesome `faBoxArchive`, tinted orange | Not fixed - known limit, Paper MCP unreachable (logged earlier in DECISIONS.md) |
| Sidebar "Data is current" card | "No data yet / Last extract Never" | Still shows real current snapshot data ("Data is current" / real date) | Not fixed - `getSnapshot`'s state-fixture set only includes `s05`, and the `s01` fixture has no `snapshot`-endpoint override to key off; fixing honestly needs a new backend fixture, logged as a real but minor gap |

Everything else (title, subtitle, card copy, button order/labels, 3-step cards' numbers/badges/body text/status, CRIS note) matches.

## S02 - Items loading (Stage 09 P9 visual-completeness pass)

Not a `?state=` fixture - it's Next.js's route-level Suspense fallback
(`app/items/loading.tsx`), shown only for the instant real data is
loading, not capturable as a stable URL screenshot. Verified by
reading the source directly against ref/S02: title "Items", spinner +
"Reading 2,840 item and depot pairs", 4 filter-bar skeleton pills
(180/90/90/100px), 8-row table skeleton with per-column skeleton bars
- matches exactly. No fix needed.

## S03 - Exceptions all clear (Stage 09 P9 visual-completeness pass)

| Element | Ref | Ours (before) | Fix |
|---|---|---|---|
| Entire screen | Rich all-clear card: checkmark circle, "All 2,840 items have enough cover", subtext, "See items closest to reorder"/"Past exceptions" buttons, "Checked today HH:MM" chip, a real "Closest to reorder point" list of 3 items | A single plain `Banner` with generic text | Built the full layout in `Exceptions.tsx`; backend `GET /sanchay/exceptions` gained `items_checked`, `checked_at` (from the matching run's `ended_at`) and `closest_to_reorder` (top-3 non-exception pairs by days_of_cover, with a real `days_until_reorder = (on_hand - reorder_point) / daily_rate` calculation) so none of it is a hardcoded figure |

Matches ref exactly: headline, subtext, button labels/order, "Checked today HH:MM" chip, and all 3 closest-to-reorder rows (days/name/depot/reorder-in-N-days/Open item link).

## S04 - Items no results (Stage 09 P9 visual-completeness pass)

| Element | Ref | Ours (before) | Fix |
|---|---|---|---|
| Empty-state icon | Search icon in a tinted circle | None | Added |
| Headline | Names the actual search term and depot ("No item matches PL 9914 0032 at Wagon depot A") | Generic "No item matches these filters" regardless of what was searched | Personalized using `query.q`/`query.depot`, falls back to the generic line when no search term is set |
| Actions | "Search all depots" / "Clear filters" / "Ask to add this item" | None | Added - "Search all depots" drops only the depot filter (keeps the search term), "Clear filters" resets everything, "Ask to add this item" links to Data sources (no real "request a new item" workflow exists to wire it to, logged as an honest scope boundary rather than a fake action) |

Verified with the exact ref filters (`q=PL 9914 0032`, `depot=WD-A`, `pattern=Lumpy`) - now matches closely.
