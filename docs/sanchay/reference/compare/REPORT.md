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
