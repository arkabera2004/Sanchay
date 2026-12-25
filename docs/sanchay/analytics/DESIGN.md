# Analytics pages — design doc (0.4)

Spec source: the pasted Analytics plan (Part 1 pages, Part 2 build order).
Data source: `docs/sanchay/analytics/DATA-AUDIT.md`. This doc is backend +
frontend scope; Prompt 1 builds only the backend sections (new tables,
rollup, endpoints); Prompt 2 builds the six pages against them.

All wireframes are ASCII boxes at a 1440px-wide frame, matching the existing
`ref/08 Forecast accuracy` layout: title + subtitle, a chips row, 4 stat
cards, then a card/table grid.

Shared behaviour (all six pages): filters `depot`, `family`, `criticality`,
`months` (12/24/36) kept in the URL; every table has **Export CSV**; item
names link to Item detail, depots to Depots, vendors to the A4 vendor row;
money in lakh/crore, quantities with thousands separators; no numbers appear
in markup that aren't API-sourced.

---

## A1. Inventory health — `/analytics/inventory`

**Purpose**: how much money is in stock, is it the right stock, and where is
it stuck.

```
┌──────────────────────────────────────────────────────────────────────────┐
│ Inventory health                                            [Export CSV] │
│ How much money is in stock, is it the right stock, where is it stuck     │
│ [Depot ▾] [Family ▾] [Criticality ▾] [12mo|24mo|36mo]      [Clear filters]│
├───────────────┬───────────────┬───────────────┬──────────────────────────┤
│ Stock value   │ Stock turns   │ Surplus value │ Non-moving value         │
│ ₹4.82 Cr      │ 3.1x          │ ₹62.4 L        │ ₹18.9 L                  │
├───────────────┴───────────────┴───────────────┴──────────────────────────┤
│ Stock value by month (line, 36mo)        │ Stock value by depot × crit   │
│ [LineChart]                              │ [StackedBar]                  │
├───────────────────────────────────────────┴──────────────────────────────┤
│ Value share: healthy / at risk / surplus / non-moving  [Donut]           │
├────────────────────────────────────────────────────────────────────────┤
│ Top surplus items                          [table, Export CSV]           │
│ Item | Depot | Surplus qty | Value | Needy depot | [Open transfer]       │
├────────────────────────────────────────────────────────────────────────┤
│ Non-moving / slow-moving                   [table, Export CSV]           │
│ Item | Depot | Months since issue | Value | Suggested action             │
└────────────────────────────────────────────────────────────────────────┘
```

| KPI / section | Formula | SQL source |
|---|---|---|
| Stock value | `Σ on_hand × unit_rate_rs` at the latest month in range | `sanchay_an_month_end_stock` join `sanchay_items` |
| Stock turns (12mo) | `annual_consumption_value / avg(month_end_stock_value)` over the trailing 12 months | `sanchay_an_month_end_stock`, `sanchay_demand_monthly` |
| Surplus value | `Σ max(0, on_hand − max_cover_days(criticality) × daily_rate) × unit_rate_rs` | `sanchay_stock_policy` (`on_hand`, `daily_rate`), `sanchay_items`, `policy.json.max_cover_days_by_criticality` |
| Non-moving value | `Σ on_hand × unit_rate_rs` where `on_hand > 0` and 0 issues in trailing 12 months | `sanchay_demand_monthly` (`qty_cleaned` sum = 0 over 12mo), `sanchay_stock_policy.on_hand`, `sanchay_items` |
| Stock value by month (line) | month-end `on_hand × unit_rate_rs`, summed per month, 36 points | `sanchay_an_month_end_stock` |
| Stock value by depot × criticality (stacked bar) | same, grouped by `depot_code, criticality` at latest month | `sanchay_an_month_end_stock`, `sanchay_items` |
| Healthy/at-risk/surplus/non-moving donut | bands from `days_of_cover` vs `reorder_point`/`max_cover_days`: at-risk = `is_exception`; surplus = `on_hand > max_cover_days × daily_rate`; non-moving = above; healthy = none of the above | `sanchay_stock_policy` |
| Top surplus items table | surplus pairs (above) joined to pairs of the same `pl_number` below `reorder_point` at another depot, that depot named as "needy" | `sanchay_stock_policy` self-join on `pl_number` |
| Non-moving/slow-moving table | non-moving = 0 issues in 12 months (settable); slow = issues in ≤3 of the last 12 months (settable); action = "Transfer" if a needy depot exists else "Review for disposal" | `sanchay_demand_monthly`, `sanchay_stock_policy`, `policy.json.analytics_thresholds` |

Rollup table: **`sanchay_an_inventory`** (one row per `pl_number, depot_code`
at refresh time — the "current" snapshot the stat cards/donut/tables read)
plus **`sanchay_an_month_end_stock`** (the 36-month history the line/stacked
chart read; this is really B1's new intake table priced up, kept under the
`sanchay_an_*` prefix per the plan's own naming since the rollup is what
exposes it to the API — see Data note below).

Filters: all four shared filters apply (depot/family/criticality narrow the
joins above; `months` controls the line chart's window, 12/24/36).

Links: item → Item detail, depot → Depots, "Open transfer" → Proposals (new
proposal flow is out of scope — links to the existing proposal list filtered
to that pair if one exists, else to Item detail).

Empty state: "No items match these filters" + Clear filters, under the stat
cards (cards show 0/₹0 rather than disappearing).

Loading state: skeleton stat cards + skeleton chart boxes, same pattern as
existing `SkeletonPage`.

---

## A2. ABC–VED analysis — `/analytics/abc-ved`

**Purpose**: which items deserve the tightest control.

```
┌──────────────────────────────────────────────────────────────────────────┐
│ ABC–VED analysis                                             [Export CSV]│
│ Which items deserve the tightest control                                 │
│ [Depot ▾] [Family ▾] [Criticality ▾] [12mo|24mo|36mo]      [Clear filters]│
├───────────────┬───────────────┬───────────────┬──────────────────────────┤
│ A items       │ V items       │ AV items      │ CD items                 │
│ 52 · ₹3.4 Cr  │ 61 · ₹2.1 Cr  │ 19 · ₹1.2 Cr   │ 11 · ₹8.4 L               │
├──────────────────────────────────────────────────────────────────────────┤
│            V            E            D                                   │
│   A   [AV n·₹]    [AE n·₹]    [AD n·₹]                                   │
│   B   [BV n·₹]    [BE n·₹]    [BD n·₹]       [Heatmap, click → filters]  │
│   C   [CV n·₹]    [CE n·₹]    [CD n·₹]                                   │
├──────────────────────────────────────────────────────────────────────────┤
│ Control guide: AV/AE/BV → weekly, tight · CD → monthly, loose [fixed text]│
├──────────────────────────────────────────────────────────────────────────┤
│ Items in AV                                        [table, Export CSV]   │
│ Item | Family | ABC | VED | Annual value | Service level | Cadence | Stock│
└──────────────────────────────────────────────────────────────────────────┘
```

| KPI / section | Formula | SQL source |
|---|---|---|
| ABC class | sort items by trailing-12mo `annual_consumption_value` desc; cumulative share ≤70% → A, next ≤20% (≤90% cumulative) → B, remainder → C (thresholds settable in `policy.json.analytics_thresholds.abc_split`, default `[0.70, 0.90]`) | `sanchay_demand_monthly` × `sanchay_items.unit_rate_rs` |
| VED class | `safety`/`vital` → V, `essential` → E, `desirable` → D | `sanchay_items.criticality` |
| Matrix cells | `count(*)`, `sum(annual_value)` grouped by `(abc, ved)` | `sanchay_an_abc_ved` |
| Stat cards (A / V / AV / CD) | item count + value share of each named group vs. the whole matrix | `sanchay_an_abc_ved` |
| Control guide | fixed text per cell, not computed — `{"AV": "weekly, tight", ..., "CD": "monthly, loose"}` constant in `analytics.py` | — |
| Table | item, family, abc, ved, annual value, current `service_level` (from `policy.json.service_level_by_criticality`), `review_period` (from `policy.json.review_period_by_criticality`), current stock value | `sanchay_an_abc_ved` join `sanchay_items`, `sanchay_stock_policy` |

Rollup table: **`sanchay_an_abc_ved`** — one row per `pl_number` (ABC/VED is
an item-level classification, not per depot-pair; depot filter narrows the
consumption used to compute `annual_consumption_value` and the stock-value
column, not the classification itself, so the class a given item lands in
stays stable across depot filters while its value column does not — logged
as an open question below).

Filters: depot/family/criticality narrow the table and the matrix's value
column; `months` controls the window `annual_consumption_value` is measured
over (annualised: `months`-window total × 12/months).

Links: `cell=AV` query param filters the table to that cell (client-side on
the already-fetched table, or a server `cell` filter — see endpoint below);
item → Item detail.

Empty/loading states: same shared pattern.

---

## A3. Consumption trends — `/analytics/consumption`

**Purpose**: what is being used, where, when, and is it changing.

```
┌──────────────────────────────────────────────────────────────────────────┐
│ Consumption trends                                            [Export CSV]│
│ What is being used, where, when, and is it changing                      │
│ [Depot ▾] [Family ▾] [Criticality ▾] [12mo|24mo|36mo]      [Clear filters]│
├───────────────┬───────────────┬───────────────┬──────────────────────────┤
│ Issues (12mo) │ Growth vs     │ Seasonal      │ New                      │
│ ₹X value      │ prior year    │ items count   │ items / Lumpy count      │
├───────────────────────────────────────────┬──────────────────────────────┤
│ Monthly issues by family (line, 36mo)      │ Family × month heatmap      │
│ [LineChart]                                │ [Heatmap]                   │
├───────────────────────────────────────────┴──────────────────────────────┤
│ Issues per 100 wagons by depot              [BarChart]                   │
├──────────────────────────────────────────────────────────────────────────┤
│ Biggest movers                             [table, Export CSV]           │
│ Item | Depot | Last 6mo | Prior 6mo | Change %                           │
├──────────────────────────────────────────────────────────────────────────┤
│ Level shifts detected                      [table, Export CSV]           │
│ Item | Depot | Shift % | Month | Note                                    │
└──────────────────────────────────────────────────────────────────────────┘
```

| KPI / section | Formula | SQL source |
|---|---|---|
| Issues last 12mo (value) | `Σ qty_cleaned × unit_rate_rs` over trailing 12 months | `sanchay_demand_monthly` × `sanchay_items` |
| Growth vs year before | `(value(last 12mo) − value(prior 12mo)) / value(prior 12mo)` | same, 24-month window split in two |
| Seasonal / Lumpy / New counts | count of pairs by `pattern_label` | `sanchay_profile` |
| Monthly issues by family (line) | `Σ qty_cleaned` grouped by `(family, month)`, 36 points per family | `sanchay_demand_monthly` × `sanchay_items.family` |
| Seasonality heatmap | `avg(month qty) / family's overall monthly average`, grouped by `(family, calendar_month)` | `sanchay_demand_monthly` × `sanchay_items.family` |
| Issues per 100 wagons by depot | `monthly issues / wagons_based(depot, month) × 100`, latest month in range | `sanchay_demand_monthly`, `sanchay_an_fleet_holdings` (new B1 table) |
| Biggest movers table | `pct_change = (sum(last 6mo) − sum(prior 6mo)) / sum(prior 6mo)`, filtered to `abs(pct_change) ≥ 0.20` (settable) | `sanchay_demand_monthly` |
| Level shifts table | `pl_number, depot_code, level_shift_pct, ` month inferred from `level_shift_note`'s text, `level_shift_note` | `sanchay_profile` where `level_shift_detected = 1` |

Rollup table: **`sanchay_an_consumption`** — pre-aggregated
`(family, month)` and `(depot_code, month)` totals so the line chart and the
wagons-per-100 bar read without re-scanning `sanchay_demand_monthly`'s 100K+
rows per request; movers/level-shifts/seasonality read the underlying
`sanchay_demand_monthly`/`sanchay_profile` tables directly (already indexed
by `(pl_number, depot_code, month)`, cheap enough at this scale without a
separate rollup).

Filters: depot/family/criticality narrow every section; `months` sets the
line chart/heatmap window.

Links: item/depot links on the movers and level-shift tables.

Empty/loading: shared pattern.

---

## A4. Vendor performance — `/analytics/vendors`

**Purpose**: which vendors deliver late, and how late.

```
┌──────────────────────────────────────────────────────────────────────────┐
│ Vendor performance                                            [Export CSV]│
│ Which vendors deliver late, and how late                                 │
│ [Depot ▾] [Family ▾] [Criticality ▾] [12mo|24mo|36mo]      [Clear filters]│
├───────────────┬───────────────┬───────────────┬──────────────────────────┤
│ Delivered ≤15d of promise │ Avg delay(d) │ Avg real LT(d)│ Unreliable share│
├──────────────────────────────────────────────────────────────────────────┤
│ Vendor scorecard                            [table, Export CSV]          │
│ Vendor | Group | Orders | Value | Delivered ≤15d % | Avg delay | Real LT │
│ vs promised | Band | Trend [sparkline]                                   │
├───────────────────────────────────────────┬──────────────────────────────┤
│ Promised vs actual lead time (scatter/bar) │ Delivered ≤15d % by quarter │
├───────────────────────────────────────────┴──────────────────────────────┤
│ Single-source items                        [table, Export CSV]           │
│ Item | Vendor group | Sole vendor | Orders in range                      │
└──────────────────────────────────────────────────────────────────────────┘
```

| KPI / section | Formula | SQL source |
|---|---|---|
| Delivered within `vendor_on_time_window_days` of promise % (headline, `delivered_within_window_pct`) | `count(receipts where last received_on − promised_on ≤ window_days) / count(received orders)`, `window_days` from `policy.json` (default 15) | `sanchay_an_receipts` (B1) join `sanchay_orders` |
| Avg delay (days) | `avg(last received_on − promised_on)` over late ones (0 floor not applied — true signed average) | same |
| Avg real lead time | `avg(last received_on − ordered_on)` | same |
| Unreliable vendor share | `count(orders from vendors.unreliable = 1) / count(all orders)` | `sanchay_orders` join `sanchay_vendors` |
| Vendor scorecard | per `vendor_name`: `orders = count`, `value = Σ qty×unit_rate_rs`, `delivered_within_window_pct`/`avg_delay` as above, `real_lt_vs_promised = avg_real_lt − mean_lead_time_days`, `band` from `avg_delay_days` — Good (≤10d), Watch (10–15d), Poor (>15d) (settable), `trend` = `delivered_within_window_pct` last 3 months vs prior 3 | `sanchay_an_vendors` |

**F0.2 (replaces the earlier `on_time_pct` headline)**: the generator
always delivers a PO 0–12 days after `due_on` (never early), and `due_on`
is never before `promised_on` — so a strict `delivered_on ≤ promised_on`
headline is true for ~0.5% of deliveries across every vendor in this
dataset, reliable or not, and can't tell vendors apart (logged in
CONTRACT-GAPS.md). The headline and every per-vendor/per-quarter figure on
this page now reads **"delivered within `vendor_on_time_window_days` days
of promise"** (`policy.json`, default 15) instead, computed consistently
everywhere `on_time_pct` used to appear on this page (headline, scorecard
rows, quarterly series) — this does differentiate vendors (the same
~11-days-late-average-vs-~19 split the earlier `avg_delay_days`-based
band already surfaced). `avg_delay_days` is unchanged.
| Promised vs actual scatter | one point per delivered order: `(promised_on − ordered_on)` vs `(last received_on − ordered_on)` | `sanchay_an_receipts` join `sanchay_orders` |
| Delivered within window % by quarter | grouped by `quarter(ordered_on)` | same |
| Single-source items | items whose `vendor_group` has exactly 1 distinct `vendor_name` ever ordering it in range | `sanchay_orders` join `sanchay_items` |

Rollup table: **`sanchay_an_vendors`** (one row per vendor, the scorecard's
own numbers) + reuses the new **`sanchay_an_receipts`** intake table (B1)
for the scatter/quarter series (order-level, not pre-aggregated further —
~9.6K rows, cheap to scan per request with an index on `ordered_on`).

Filters: `family`/`criticality` narrow via the items the vendor supplies;
`depot` narrows orders to that depot; `months` sets the quarter-series
window.

Links: vendor name is the anchor other pages link to (A1 doesn't link here;
A5's at-risk table does); item → Item detail.

Empty/loading: shared pattern.

---

## A5. Orders and dues — `/analytics/orders`

**Purpose**: what is on order, what is overdue, and will it land in time.

```
┌──────────────────────────────────────────────────────────────────────────┐
│ Orders and dues                                                [Export CSV]│
│ What is on order, what is overdue, will it land in time                  │
│ [Depot ▾] [Family ▾] [Criticality ▾] [12mo|24mo|36mo]      [Clear filters]│
├───────────────┬───────────────┬───────────────┬──────────────────────────┤
│ Open orders   │ Overdue       │ Value overdue │ Lands after stockout     │
│ n · ₹value    │ n             │ ₹value        │ n                        │
├──────────────────────────────────────────────────────────────────────────┤
│ Ageing buckets: 0-30 / 31-60 / 61-90 / >90 days   [BarChart, count+value] │
├──────────────────────────────────────────────────────────────────────────┤
│ Value due by month, next 6 months                  [BarChart]            │
├──────────────────────────────────────────────────────────────────────────┤
│ At-risk dues                                [table, Export CSV]          │
│ PO | Item | Depot | Vendor | Due | Days late | Cover left | Gap | →Proposal│
├──────────────────────────────────────────────────────────────────────────┤
│ Proposals funnel: drafted → approved → demand raised     [Funnel]        │
└──────────────────────────────────────────────────────────────────────────┘
```

| KPI / section | Formula | SQL source |
|---|---|---|
| Open orders (count, value) | `count/Σ qty×unit_rate_rs` where `status = 'open'` | `sanchay_orders` × `sanchay_items` |
| Overdue orders / value | open orders where `due_on < as_of` | same |
| Lands after stockout | open orders where `due_on − as_of > days_of_cover` for that pair | `sanchay_orders`, `sanchay_stock_policy` |
| Ageing buckets | `as_of − due_on` bucketed `0–30 / 31–60 / 61–90 / >90` (edges inclusive on the lower bound: 30 and 31 are different buckets, same for 60/61, 90/91) | `sanchay_orders` |
| Value due by month (next 6) | `Σ qty×unit_rate_rs` grouped by `month(due_on)`, open orders only, next 6 calendar months from `as_of` | `sanchay_orders` × `sanchay_items` |
| At-risk dues table | open orders joined to `sanchay_stock_policy` for `days_of_cover`; `gap_days = (due_on − as_of) − days_of_cover`; linked to the pending proposal for that pair if one exists | `sanchay_orders`, `sanchay_stock_policy`, `sanchay_proposal` |
| Funnel | `count(sanchay_proposal)` → `count(status='approve')` → `count(status='approve' and demand_qty > 0)` | `sanchay_proposal` |

Rollup table: **`sanchay_an_orders`** — pre-joined `sanchay_orders` ×
`sanchay_items` × `sanchay_stock_policy` with `days_late`/`gap_days`/`bucket`
already computed, so the ageing/at-risk/monthly-due sections read one table.

Filters: depot/family/criticality narrow the join; `months` means "orders
placed in the last N months" (F0.6) — it narrows the ageing buckets,
value-due-by-month and at-risk table (all filtered by `ordered_on`), but
`open_orders`/`overdue`/`lands_after_stockout_count` always cover every
open order regardless of `months`, since those are a point-in-time fact,
not a historical window.

Links: PO/item → Item detail, depot → Depots, "→Proposal" → the existing
proposal detail page for that pair's pending proposal if any.

Empty/loading: shared pattern; the ageing bars and funnel show all-zero
rather than disappearing when a filter has no open orders.

---

## A6. Decisions and impact — `/analytics/impact`

**Purpose**: what officers decided, how fast, and what Sanchay changed vs
the AAC method.

```
┌──────────────────────────────────────────────────────────────────────────┐
│ Decisions and impact                                           [Export CSV]│
│ What officers decided, how fast, and what changed vs AAC                 │
│ [Depot ▾] [Family ▾] [Criticality ▾] [12mo|24mo|36mo]      [Clear filters]│
├───────────────┬───────────────┬───────────────┬──────────────────────────┤
│ Decided       │ Approval rate │ Median time   │ Moved out of <30d band   │
├──────────────────────────────────────────────────────────────────────────┤
│ Approved / changed / rejected per week      [BarChart]                   │
├───────────────────────────────────────────┬──────────────────────────────┤
│ Reject reasons (counts)       [table]      │ Sanchay vs AAC accuracy     │
│                                             │ by pattern  [BarChart]      │
├──────────────────────────────────────────────────────────────────────────┤
│ AAC change value: buy-more vs buy-less     [BarChart, ₹]                 │
├──────────────────────────────────────────────────────────────────────────┤
│ By depot                                    [table, Export CSV]          │
│ Depot | Proposals | Approval % | Median time | Value approved            │
└──────────────────────────────────────────────────────────────────────────┘
```

| KPI / section | Formula | SQL source |
|---|---|---|
| Decided / approval rate | `count(status != 'pending')` / `count(status='approve') / count(decided)` | `sanchay_proposal` |
| Median time to decide | `median(decided_at − created_at)` over decided proposals | `sanchay_proposal` |
| Moved out of <30d band | count of pairs that were `is_exception` with "under 30 days" tag at proposal creation and no longer are at the latest `sanchay_stock_policy` read | `sanchay_proposal`, `sanchay_stock_policy` (current snapshot only — no history table for this, logged below) |
| Approved/changed/rejected per week | `count(*)` grouped by `(status, week(decided_at))` | `sanchay_proposal` |
| Reject reasons | `count(*)` grouped by `decision_reason` where `status = 'reject'` | `sanchay_proposal` |
| Sanchay vs AAC by pattern | reuses `GET /sanchay/accuracy`'s `by_pattern` computation (`backtest_accuracy()`), not re-derived | `sanchay_backtest`, `sanchay_item_depot.pattern` |
| AAC change value | `Σ (aac_proposed − aac_on_record) × unit_rate_rs` split by sign (positive = "says buy more", negative = "frees money") | `sanchay_stock_policy.aac_proposed`, `sanchay_item_depot.aac_on_record`, `sanchay_items.unit_rate_rs` |
| By-depot table | proposals/approval%/median time grouped by `depot_code`, value approved = `Σ demand_qty × unit_rate_rs` where `status='approve'` | `sanchay_proposal` × `sanchay_items` |

Rollup table: **`sanchay_an_impact`** — one row per decided proposal with
its computed `decide_seconds`, `value`, and depot/pattern joined in, so the
funnel/reasons/by-depot sections read one table; the Sanchay-vs-AAC panel
calls the existing accuracy function directly rather than duplicating it
into the rollup.

Filters: depot/family/criticality narrow via the proposal's pair; `months`
windows `decided_at`.

Links: proposal rows aren't listed individually here (the existing
Proposals list page already does that) — depot → Depots.

Empty/loading: shared pattern.

---

## New tables (`sanchay_an_*`)

All created in `accelerators/sanchay/wayam_sanchay/store.py`'s `SCHEMA`
alongside the existing tables, dropped/recreated by `reset_schema()` like
every other `sanchay_*` table (the `an_` prefix doesn't exempt them).

**Intake tables (B1 — raw history, not pre-aggregated):**

```sql
CREATE TABLE IF NOT EXISTS sanchay_an_month_end_stock (
    pl_number TEXT NOT NULL, depot_code TEXT NOT NULL, month TEXT NOT NULL,
    on_hand REAL NOT NULL, days_at_zero INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (pl_number, depot_code, month)
);
CREATE TABLE IF NOT EXISTS sanchay_an_receipts (
    po_no TEXT NOT NULL, pl_number TEXT NOT NULL, depot_code TEXT NOT NULL,
    received_on TEXT NOT NULL, qty REAL NOT NULL
    -- no single-column PK: a PO has several receipt rows (partial deliveries)
);
CREATE TABLE IF NOT EXISTS sanchay_an_fleet_holdings (
    depot_code TEXT NOT NULL, month TEXT NOT NULL, wagons_based INTEGER NOT NULL,
    PRIMARY KEY (depot_code, month)
);
CREATE TABLE IF NOT EXISTS sanchay_an_overhaul_schedule (
    depot_code TEXT NOT NULL, month TEXT NOT NULL, wagons_due INTEGER NOT NULL,
    PRIMARY KEY (depot_code, month)
);
```

**Rollup tables (B2 — one per page, written by the refresh job):**

```sql
CREATE TABLE IF NOT EXISTS sanchay_an_inventory (
    pl_number TEXT NOT NULL, depot_code TEXT NOT NULL,
    stock_value REAL NOT NULL, surplus_value REAL NOT NULL DEFAULT 0,
    non_moving_value REAL NOT NULL DEFAULT 0, months_since_last_issue INTEGER,
    band TEXT NOT NULL,            -- healthy|at_risk|surplus|non_moving
    needy_depot TEXT,              -- another depot below reorder point for this pl_number, if any
    PRIMARY KEY (pl_number, depot_code)
);
CREATE TABLE IF NOT EXISTS sanchay_an_abc_ved (
    pl_number TEXT PRIMARY KEY,
    abc_class TEXT NOT NULL, ved_class TEXT NOT NULL,
    annual_value REAL NOT NULL, value_share REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS sanchay_an_consumption (
    family TEXT NOT NULL, depot_code TEXT, month TEXT NOT NULL,
    qty REAL NOT NULL, value REAL NOT NULL,
    PRIMARY KEY (family, depot_code, month)
);
CREATE TABLE IF NOT EXISTS sanchay_an_vendors (
    vendor_name TEXT PRIMARY KEY, vendor_group TEXT NOT NULL,
    orders_count INTEGER NOT NULL, value REAL NOT NULL,
    on_time_pct REAL NOT NULL, avg_delay_days REAL NOT NULL,
    avg_real_lead_time_days REAL NOT NULL, band TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS sanchay_an_orders (
    po_no TEXT PRIMARY KEY, pl_number TEXT NOT NULL, depot_code TEXT NOT NULL,
    vendor_name TEXT NOT NULL, due_on TEXT NOT NULL, days_late INTEGER NOT NULL DEFAULT 0,
    bucket TEXT NOT NULL,          -- current|0-30|31-60|61-90|90+
    value REAL NOT NULL, gap_days REAL
);
CREATE TABLE IF NOT EXISTS sanchay_an_impact (
    proposal_id INTEGER PRIMARY KEY, depot_code TEXT NOT NULL, pattern TEXT,
    status TEXT NOT NULL, decide_seconds REAL, value REAL NOT NULL DEFAULT 0,
    decided_week TEXT
);
```

`policy.json` additions (B2):

```json
"analytics_thresholds": {
  "non_moving_months": {"value": 12, "source": "assumed"},
  "slow_moving_max_months_with_issues": {"value": 3, "source": "assumed"},
  "abc_split": {"value": [0.70, 0.90], "source": "assumed"},
  "mover_change_pct": {"value": 0.20, "source": "assumed"},
  "vendor_band_avg_delay_days": {"value": [10, 15], "source": "assumed"},
  "vendor_on_time_window_days": {"value": 15, "source": "assumed"}
}
```

## Endpoints

All under `/sanchay/analytics`, reading only the `sanchay_an_*` tables
(never re-deriving from CSVs or re-running the rollup inline) so they stay
under 300ms. Common query params on every `GET`: `depot`, `family`,
`criticality`, `months` (`12|24|36`, default 12), plus `page`/`page_size` on
table-shaped responses.

```
GET /sanchay/analytics/inventory
  → { stock_value, stock_turns, surplus_value, non_moving_value,
      stock_value_by_month: [{month, value}],
      stock_value_by_depot: [{depot_code, criticality, value}],
      bands: {healthy, at_risk, surplus, non_moving},
      top_surplus: {total, page, page_size, rows: [{pl_number, description,
        depot_code, surplus_qty, value, needy_depot}]},
      non_moving: {total, page, page_size, rows: [{pl_number, description,
        depot_code, months_since_last_issue, value, action}]} }

GET /sanchay/analytics/abc-ved
  → { matrix: [{abc, ved, count, value}],
      stat_cards: {a_items: {count, value}, v_items: {...}, av_items: {...}, cd_items: {...}},
      control_guide: {"AV": "weekly, tight", ...},
      table: {total, page, page_size, rows: [{pl_number, description, family,
        abc_class, ved_class, annual_value, service_level, review_period, stock_value}]} }
  # cell=<AV|AE|...> narrows `table` server-side

GET /sanchay/analytics/consumption
  → { issues_value_12mo, growth_pct, pattern_counts: {Seasonal, Lumpy, Steady, New},
      by_family_month: [{family, month, qty}],
      seasonality: [{family, calendar_month, index}],
      issues_per_100_wagons: [{depot_code, value}],
      movers: {total, page, page_size, rows: [{pl_number, description, depot_code,
        last_6mo, prior_6mo, change_pct}]},
      level_shifts: {total, page, page_size, rows: [{pl_number, description, depot_code,
        shift_pct, month, note}]} }

GET /sanchay/analytics/vendors
  → { delivered_within_window_pct, avg_delay_days, avg_real_lead_time_days, unreliable_share,
      scorecard: {total, page, page_size, rows: [{vendor_name, vendor_group, orders_count,
        value, delivered_within_window_pct, avg_delay_days, real_lt_vs_promised, band, trend_pct}]},
      promised_vs_actual: [{promised_days, actual_days}],
      on_time_by_quarter: [{quarter, delivered_within_window_pct}],
      single_source: {total, page, page_size, rows: [{pl_number, description, vendor_group,
        vendor_name}]} }

GET /sanchay/analytics/orders
  → { open_orders: {count, value}, overdue: {count, value},
      lands_after_stockout_count,
      ageing: [{bucket, count, value}],
      value_due_by_month: [{month, value}],
      at_risk: {total, page, page_size, rows: [{po_no, pl_number, description, depot_code,
        vendor_name, due_on, days_late, days_of_cover, gap_days, proposal_id}]},
      funnel: {drafted, approved, demand_raised} }

GET /sanchay/analytics/impact
  → { decided_count, approval_rate, median_decide_hours, moved_out_of_30d_count,
      by_week: [{week, approved, changed, rejected}],
      reject_reasons: [{reason, count}],
      accuracy_by_pattern: [{pattern, sanchay_accuracy_pct, aac_accuracy_pct}],
      aac_change_value: {buy_more, buy_less},
      by_depot: {total, page, page_size, rows: [{depot_code, proposals, approval_pct,
        median_decide_hours, value_approved}]} }

POST /sanchay/analytics/refresh
  (stores_officer or controlling_officer only) → { refreshed_at, rows_by_table: {...} }

GET /sanchay/analytics/{page}/export?table=<name>&<same filters>
  → text/csv, same rows as that page's table section (e.g. table=top_surplus,
  non_moving, abc_ved, movers, level_shifts, scorecard, single_source,
  at_risk, by_depot)
```

Pydantic response models go in `schemas.py` alongside the existing
`*Out`/`*Row` classes, following the same naming (`InventoryOut`,
`AbcVedOut`, etc.).

## Rollup job

`accelerators/sanchay/wayam_sanchay/analytics.py`: one pure function per
page (`rollup_inventory(conn, as_of)`, `rollup_abc_ved(conn, as_of)`, …),
each reading the base tables and `INSERT OR REPLACE`-ing its own
`sanchay_an_*` table; a `run_analytics_rollup(conn, as_of)` that calls all
six in order and returns `{table: row_count}`. Called from two places:

1. `api.py`'s `create_run`, right after `workflow.run(...)` returns for
   `kind == "weekly"` (status `done` or `paused` — `recoupment_planner`, the
   last step, has already run in both cases; only a consent pause follows
   it). This is a plain function call after the workflow, not a new
   `@step`, per the plan's "NOT a new agent step".
2. `POST /sanchay/analytics/refresh`, gated the same way `require_admin`
   gates admin-only routes (a new `require_stores_or_controlling`
   dependency).

## Sidebar changes

A new `ANALYTICS` nav group under `MODELS` in
`web/src/components/shell/Sidebar.tsx`, six items (Inventory health,
ABC–VED analysis, Consumption trends, Vendor performance, Orders and dues,
Decisions and impact) routing to `/analytics/{inventory,abc-ved,consumption,
vendors,orders,impact}`, using existing icons from the registry (closest
matches: `chart-line`/`chart-pie`/`chart-bar`/`truck`/`clipboard-list`/
`check-circle` — exact names confirmed against `web/src/components/ui/
icons.tsx` in Prompt 2, not guessed here).

## Test plan (B7, backend; V-series in Prompt 3 covers frontend+e2e)

- One hand-worked 3–5 row fixture per formula in the tables above (stock
  value, stock turns, surplus, non-moving, ABC split, VED mapping, ageing
  bucket edges, movers %, on-time %, avg delay, median decide time, AAC
  change value) — expected number computed by hand in the test, not by
  calling the function under test with different inputs.
- ABC split sums to 100% of value across A+B+C for a given fixture.
- Ageing bucket edges: days_late of exactly 30/31, 60/61, 90/91 each land in
  the expected bucket.
- Non-moving edge: exactly 12 months since last issue is non-moving; 11
  months 29 days is not (settable threshold, tested at its default).
- Every endpoint: response shape, each filter alone, an impossible-filter
  empty result, rights (depot-restricted caller only sees their depot),
  p95 under 300ms against the full 2,840-pair dataset.
- CSV export row count equals the same filtered table's API row count.
- Run only in `/tmp/sanchay-verify` (a worktree), never in this checked-out
  copy, since `pytest`'s session fixture deletes/rebuilds `var/sanchay.db`.

## Task list

**Prompt 1 (backend, this doc's own B1–B8):**
B1 intake (4 new tables, `analysis.py`/`COLUMN_MAPS` additions) → B2 rollup
module + `policy.json` thresholds → B3 wire into weekly run + refresh
endpoint → B4 six GET endpoints → B5 CSV export → B6 rights → B7 tests →
B8 restart, curl, API-SAMPLES.md, ruff, pytest.

**Prompt 2 (frontend):**
F1 chart primitives (LineChart, BarChart, StackedBar, Heatmap, Donut) → F2
sidebar group → F3 shared filter bar + export button → F4–F9 the six pages
→ F10 screenshot + compare to ref.

## Open questions — resolved (F0.6)

1. **A2's depot filter / ABC-VED classification level — resolved: item
   level, across all depots.** ABC/VED is classified per `pl_number` using
   consumption summed across every depot; `depot` only narrows which
   items appear (those actually stocked there) and that item's own
   stock-value column — it never reclassifies an item into a different
   cell for different depots. Matches the already-shipped behaviour,
   confirmed as intended.
2. **A5's `months` filter — resolved: "orders placed in the last N
   months."** Implemented in `get_orders_analytics()`: `months` now
   filters by `ordered_on` for the ageing buckets, value-due-by-month and
   at-risk table, while `open_orders`/`overdue`/`lands_after_stockout_count`
   always cover every open order regardless of `months` (confirmed: these
   headline stat cards are a point-in-time fact, not a historical window).
3. **A6's "moved out of under-30-days band" approximation — resolved:
   accepted as-is.** Still computed by comparing the proposal's state at
   creation against today's snapshot, not a true time series (a real fix
   needs a `sanchay_stock_policy` history table, out of scope). The
   frontend (Prompt 2) labels this figure "approx." with a tooltip
   explaining why, rather than presenting it as an exact count.
4. **Rights — resolved: keep `stores_officer` + `X-Depot`.** No
   separate `depot_officer` role; unchanged from B6.
5. **A1's "Open transfer" link / every table's item link — resolved:
   Item detail for that item at that depot.** Every `pl_number` +
   `depot_code` pair across every analytics table links to
   `/items/{pl_number}/{depot_code}` (Item detail), confirmed as the
   target for Prompt 2 rather than a dedicated transfer-creation flow
   that doesn't exist in this build.
