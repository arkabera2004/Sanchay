# ABC-VED matrix polish

Before/after for the ABC-VED analysis page's matrix, plus a proportion check
across the other 5 analytics pages. All screenshots at 1440x900+ (viewport
height extended where needed so the app shell's internal scroll container
doesn't cut off below-the-fold content in a full-page capture).

## Root cause

The shared `Heatmap` component (`web/src/components/ui/charts/Heatmap.tsx`,
used by both A2's ABC x VED matrix and A3's seasonality index) rendered its
SVG with `width="100%"` against a small intrinsic `viewBox`. Wrapped in a
much wider card, the browser stretched the whole chart - cell size, every
number, row/column letters - up to fill the card. That one `width="100%"`
is what produced ~48px numbers, ~220x150px cells and a 4px border that
didn't match the orange theme (an unrelated side effect of hover/hover-focus
styling colliding with selection styling).

## Before / after

| | Before | After |
|---|---|---|
| ABC-VED matrix | ![before](before-abc-ved.png) | ![after](after-abc-ved.png) |
| Consumption trends (seasonality heatmap, same shared component) | ![before](before-consumption.png) | ![after](after-consumption.png) |

## Matrix close-up at the 3 required widths

| 1366 | 1440 | 1920 |
|---|---|---|
| ![1366](after-abc-ved-matrix-1366.png) | ![1440](after-abc-ved-matrix-1440.png) | ![1920](after-abc-ved-matrix-1920.png) |

The matrix caps at its own intrinsic size (cells 88-120px wide, 68px tall)
and never stretches past it, regardless of how wide the card is - it just
sits left-aligned against its own headers, the way the Forecast accuracy
page's chart does.

## What changed (S1-S6)

1. **Compact matrix** - cells capped at their intrinsic pixel size instead
   of stretching to the card; count (20px) and value (12px) sized under the
   stat-card number (30px); column/row letters get a one-line caption.
2. **Colour** - a 5-step sequential ramp (`--color-heat-1..5`, light to a
   desaturated dark rust) replaces single-hue opacity; empty cells read "0".
3. **Tooltip** - flips below/right to stay beside the hovered cell and
   never cover the axis headers; dark rounded style; still hides on
   mouseleave/blur (unchanged).
4. **Selection** - 2px action-orange border + light orange tint, no blue;
   a "Showing B · E — N items ✕" chip above the Items table clears it.
5. **Layout** - matrix/Control guide columns at 3fr/2fr (both already
   equal-height and top-aligned via CSS grid's default stretch).
6. **Control guide** - now a Cell | Review | Control table; each cell chip
   is coloured like its matrix cell, clicking a row selects that cell, and
   the selected row is highlighted.

## S7: proportion check, other 5 pages

Checked Inventory health, Consumption trends, Vendor performance, Orders
and dues, and Decisions and impact at 1366/1440/1920 width:

- Every chart component (`LineChart`, `BarChart`, `StackedBar`,
  `IssuesPerMonth`, `ForecastChart`) already renders at 200-240px tall,
  in range of the Forecast accuracy reference.
- Every card already uses the same `p-5` padding and `gap-4` grid spacing
  as Forecast accuracy.
- No text exceeds 30px (`ts-title`) anywhere except the page `<h1>` and the
  stat-card-style numbers that already use that same token elsewhere.
- Nothing overflows at any of the 3 widths.
- The one other `Heatmap` consumer (Consumption's seasonality-by-family
  matrix) is fixed by the same S1/S2 changes to the shared component.

No further outliers found - no additional fixes needed for S7.

## S9 verification

- `tsc --noEmit`: clean.
- `npm run lint`: 0 errors / 0 warnings.
- `npm run build`: succeeds (via `scripts/demo_start.sh` after `rm -rf web/.next`).
- `playwright test --workers=1`: 77 passed, 1 conditional skip (pre-existing,
  data-dependent - no decidable proposal in the sample data), 0 failed,
  across analytics.spec.ts + sanchay.spec.ts + role-switch.spec.ts. Added 3
  new tests for this task (tooltip hides on mouse leave, the selection chip
  filters and clears, no cell ever shows "-").
  Note: the pre-existing "keyboard navigation: filter selects ... reachable"
  test is flaky under the default concurrent worker count on this machine -
  reproduces the same way on unmodified `main` (confirmed by stashing this
  branch's changes and rerunning), and is stable at `--workers=1`.
- `axe`: 0 serious/critical violations on all 6 analytics pages (existing
  accessibility suite, unchanged pass rate).
