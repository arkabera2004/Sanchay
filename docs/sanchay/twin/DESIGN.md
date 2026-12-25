# Digital twin — design doc

**Design only — no feature code in this doc or this commit.** Branch
`sanchay/twin`, backend 8020 / frontend 3020.

**Goal**: a live virtual copy of the 12-depot stores network that can run
forward in time (90/180 days) and answer "what if" questions, without ever
writing to the real proposals/policy the officer-facing app runs on.

## Sources read before writing this doc

- `docs/sanchay/analytics/DESIGN.md` — page/wireframe/endpoint/task-list
  conventions this doc follows exactly, so the twin reads as the same
  product as Analytics, not a bolt-on.
- `sanchay_forecast` (`store.py`): `pl_number, depot_code, month, model,
  q10, q50, q90, confidence_band, is_fallback` — one row per pair per
  future month, already quantile-shaped.
- `sanchay_stock_policy`: `daily_rate, days_of_cover, lead_time_days,
  sd_lead_time_days, lead_time_source, late_share, sd_daily, safety_stock,
  reorder_point, aac_proposed, on_hand, dues_on_time, is_exception,
  exception_tags, surplus_at_donor` — every pair's already-computed policy
  numbers, including lead-time mean+spread already resolved per the
  existing `lead_time_source: purti, fallback: purchase_order` rule
  (`policy.py`, `purti.py`).
- `sanchay_orders`: `po_no, pl_number, depot_code, vendor_name, qty,
  ordered_on, promised_on, due_on, status` — open orders with real
  due dates, for "arrivals already in flight."
- `purti.py`'s `build_vendor_lead_time_index()`: `{(vendor_name, family):
  {mean_days, sd_days, late_share, n}}` from real PO-to-receipt history —
  the per-(vendor, family) lead-time spread the engine's vendor-delay
  knob perturbs. `sanchay_vendors` also carries a planted
  `mean_lead_time_days`/`lead_time_spread_days`/`late_share` per vendor,
  which is the generator's ground truth these are estimating.
- `sanchay_an_fleet_holdings` (`depot_code, month, wagons_based`) and
  `sanchay_an_overhaul_schedule` (`depot_code, month, wagons_due`) — the
  fleet-size and overhaul-spike inputs T3's chart and T4's fleet-change
  knob need. `sanchay_items.wagon_use` marks which items scale with wagon
  count (join target for "does this item spike at overhaul").
- `sanchay_an_month_end_stock` (`pl_number, depot_code, month, on_hand,
  days_at_zero`) — 36 months of real month-end stock, T5's replay data and
  the validation plan's ground truth.
- `ref/08 Forecast accuracy` and the six `analytics/*` screens — the
  1440px wireframe convention, stat-card/card-grid rhythm, and the
  design tokens (`--color-action/pass/fail/amber/violet`, lakh/crore money,
  `Select`-in-URL filters) every twin page reuses rather than inventing new
  ones.

No depot has lat/long in `sanchay_depots` (`code, name, division, kind,
wagons_based` only) — T1's network view is a **schematic** node layout
(fixed grid, not a geo-map), same as the legacy `DepotMap`'s approach, not
a real map.

---

## 1. Pages

Shared conventions, same as Analytics: 1440px frame, `Depot`/`Family`/
`Criticality` filters kept in the URL where they apply, money in
lakh/crore, item/depot/vendor names link to their existing detail pages,
only design tokens (no new colours).

### T1. Network twin — `/twin/network`

**Purpose**: one glance at the whole network's health and the stock
actually moving between depots right now.

```
┌──────────────────────────────────────────────────────────────────────────┐
│ Network twin                                                [Export CSV] │
│ The 12 depots today, and what's moving between them                      │
│ [Family: All ▾] [Criticality: All ▾]              ○ Healthy ○ At risk    │
│                                                      ○ Stockout risk      │
├────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│         (WD-B)───────(WD-C)                                            │
│           │  \          │                                               │
│           │   \_________│____(WD-G)                                    │
│         (WD-A)          │      │                                       │
│           │  \        (WD-D)  (WD-H)                                   │
│           │   \_________│                                               │
│         (WD-E)        (WD-F)──(WD-I)──(WD-J)──(WD-K)──(WD-L)           │
│                                                                          │
│   [SVG node-link graph - fixed schematic layout, 12 nodes]              │
│   Node fill = days-of-cover band (red <15d, amber 15-30d, green >30d)   │
│   Node size = stock value at that depot                                │
│   Lines: solid = active transfer in transit, dashed = vendor PO in     │
│   transit, line thickness = qty                                        │
├────────────────────────────────────────────────────────────────────────┤
│ Depots at risk   │ Transfers in flight │ Vendor POs in flight │ Items  │
│ 3                │ 7                   │ 41                   │ 2,840  │
├────────────────────────────────────────────────────────────────────────┤
│ Depot summary table (sortable)                                         │
│ Depot | Days of cover (median) | At-risk items | In-transit value |    │
│ link →Depot twin (T2)                                                   │
└──────────────────────────────────────────────────────────────────────────┘
```

- **Data source**: `sanchay_depots` (nodes), `sanchay_stock_policy`
  aggregated per depot for days-of-cover band and stock value
  (join `sanchay_items.unit_rate_rs`), `sanchay_proposal` with
  `transfer_from_depot`/`depot_code` set and not yet received (solid
  lines), `sanchay_orders WHERE status = 'open'` (dashed lines, by
  `depot_code`).
- **Filters**: `family`, `criticality` — narrow which pairs count toward
  a node's colour/size and which lines show (URL-kept, same pattern as
  `AnalyticsFilterBar`).
- **Links**: click a node → `/twin/depot/{code}` (T2). Click a line →
  highlights the two endpoint depots and shows the shipment's qty/ETA in
  a tooltip (no navigation - the proposal/order is one click further via
  the existing Proposals/Depots pages, not duplicated here).
- **Empty**: no rollup has ever run → full-page empty state ("Run the
  weekly run first") with a link to `/run`, same wording pattern as
  every other page's pre-first-run state.
- **Loading**: skeleton network (12 grey circles in the same fixed
  positions + skeleton stat cards) while the one `GET
  /sanchay/twin/network` call resolves.
- **Error**: existing `error.tsx` + Retry pattern (same as every
  analytics page).

### T2. Depot twin — `/twin/depot/{code}`

**Purpose**: for one depot, every item's near-term risk, ranked.

```
┌──────────────────────────────────────────────────────────────────────────┐
│ ← Network twin                                                            │
│ Depot twin — Wagon depot A                                  [Export CSV] │
│ 90-day projected cover for every item at this depot                      │
│ [Horizon: 90d|180d] [Family ▾] [Criticality ▾] [Sort: soonest stockout▾] │
├───────────────┬───────────────┬───────────────┬──────────────────────────┤
│ Items at risk │ Likely        │ Median stock- │ Transfers that would     │
│ (p50>10%)     │ stockouts     │ out day       │ help (donor exists)      │
│ 23            │ 9             │ day 34        │ 14                       │
├────────────────────────────────────────────────────────────────────────┤
│ Likely stockout dates (next 90 days)                        [BarChart] │
│ one bar per week, height = count of pairs whose p50 stockout falls in  │
│ that week                                                               │
├────────────────────────────────────────────────────────────────────────┤
│ Risk table (sortable, paginated)                                        │
│ Item | Family | On hand | Stockout prob (90d) | Likely stockout date |  │
│ Donor depot (if any) | → Item twin (T3)                                 │
└──────────────────────────────────────────────────────────────────────────┘
```

- **Data source**: the precomputed baseline simulation for this depot
  (`sanchay_twin_baseline_daily`, see Engine) joined to `sanchay_items`/
  `sanchay_stock_policy` for the donor-depot lookup (same `needy_depot`-
  style join `sanchay_an_inventory` already does for A1).
- **Filters**: `horizon` (90|180, default 90), `family`, `criticality`,
  `sort` — URL-kept.
- **Links**: `← Network twin` back; item row → `/twin/item/{pl}/{depot}`
  (T3); donor depot name → `/twin/depot/{donor_code}`.
- **Empty**: "No items at this depot match these filters" (same
  `AppIcon name="search"` empty-state card as every analytics page).
- **Loading/Error**: same pattern as T1.

### T3. Item twin — `/twin/item/{pl}/{depot}`

**Purpose**: one pair's projected future, same visual language as the
existing Item detail's forecast chart, extended with uncertainty bands
and a stockout-probability-per-week strip.

```
┌──────────────────────────────────────────────────────────────────────────┐
│ ← Depot twin                                                              │
│ Item twin — Centre pivot liner · WD-A                                     │
│ Projected stock, 90 days out                        [Compare with proposal]│
│ [Horizon: 90d|180d]                                                        │
├────────────────────────────────────────────────────────────────────────┤
│ Projected stock path (p10/p50/p90 band)                     [LineChart]│
│   shaded band p10-p90, solid line p50, reorder point as a dashed        │
│   horizontal reference line, ▲ markers at open-order arrival dates,    │
│   ⬥ markers at overhaul-driven demand spikes                            │
├────────────────────────────────────────────────────────────────────────┤
│ Stockout probability per week (90d)                           [BarChart]│
│   one bar per week = P(on_hand reaches 0 that week) across the 500 runs │
├───────────────┬───────────────┬───────────────┬──────────────────────────┤
│ P(stockout    │ Median        │ Current       │ Current proposal's      │
│ in 90d)       │ stockout day  │ reorder point │ effect (if one exists)  │
│ 34%           │ day 41        │ 820           │ pushes stockout to day 58│
└──────────────────────────────────────────────────────────────────────────┘
```

- **Data source**: `sanchay_twin_baseline_daily` for this
  `(pl_number, depot_code)` (p10/p50/p90 per day, stockout probability
  per day), `sanchay_orders WHERE status='open'` for arrival markers,
  `sanchay_an_overhaul_schedule` joined via `sanchay_items.wagon_use` for
  spike markers, `sanchay_stock_policy.reorder_point` for the reference
  line.
- **"Compare with proposal"**: if an open `sanchay_proposal` exists for
  this pair, re-runs the same precomputed baseline with that proposal's
  `transfer_qty`/`demand_qty` added to `on_hand`/incoming on its decided
  (or, if still pending, its proposed) date, server-side, and overlays a
  second p50 line — a read-only comparison, this never changes the
  proposal itself.
- **Links**: `← Depot twin`; item name already implies the existing Item
  detail page is one hop away via T2's row link, not duplicated here.
- **Empty**: a pair with no forecast yet (brand-new item, `is_fallback`
  row only) shows "Not enough history to simulate this pair yet" instead
  of a fabricated band.
- **Loading/Error**: same pattern.

### T4. What-if simulator — `/twin/simulate`

**Purpose**: adjust the inputs below baseline, run, see the delta, save
and compare named scenarios.

```
┌──────────────────────────────────────────────────────────────────────────┐
│ What-if simulator                                                         │
│ Try a scenario against the live twin - nothing here touches real data    │
├────────────────────────────────────────────────────────────────────────┤
│ Scope: [Depot: All ▾] [Family: All ▾]                                   │
│ Inputs                                                                   │
│  Vendor delay      [+0 ──●───────── +30] days added to every lead time  │
│  Demand change     [-30% ────●───── +50%] by [Family ▾] or [Monsoon ▾]  │
│  Fleet change       [-20% ──●────── +20%] wagons based                  │
│  Service level      [Safety 99%|Vital 97%|Essential 95%|Desirable 90%]  │
│                      per-class override, default = current policy      │
│  Transfers          ( ) On  ( ) Off                                      │
│                                                   [Run scenario]         │
├────────────────────────────────────────────────────────────────────────┤
│ Results vs baseline                                                      │
│ Stockout-days │ Items at risk │ Cost now      │ Wagons held up          │
│ 412 → 571     │ 23 → 38       │ ₹1.2L → ₹1.9L │ 14 → 22                 │
│ (+159, +39%)  │ (+15)         │ (+₹0.7L)       │ (+8)                   │
├────────────────────────────────────────────────────────────────────────┤
│ [Save this scenario] name: [___________]                                │
│ Saved scenarios: Monsoon+Vendor delay | Fleet cut 10% | ...             │
│ [Compare two ▾] [Compare two ▾]                     [Show side by side] │
├────────────────────────────────────────────────────────────────────────┤
│ Side-by-side (when two scenarios chosen): same 4 metrics, two columns,  │
│ plus the stock-path chart for one chosen depot/item overlaying both     │
└──────────────────────────────────────────────────────────────────────────┘
```

- **Data source**: inputs posted to `POST /sanchay/twin/scenarios/run`;
  baseline numbers come from `sanchay_twin_baseline_daily` aggregated to
  the same four metrics for a fair comparison.
- **Save/compare**: `POST /sanchay/twin/scenarios` (name + inputs +
  results snapshot), `GET /sanchay/twin/scenarios` (list), `GET
  /sanchay/twin/scenarios/{id}` (detail) — see Tables/Endpoints.
- **Rights**: only `controlling_officer` (or `admin`) can `POST` a save;
  `stores_officer` can run an interactive scenario (not saved) scoped to
  their own depot only — see Rights below.
- **Empty**: no saved scenarios yet → "No scenarios saved yet" under the
  save box, not an empty-state card (this section is always usable even
  with zero saved scenarios).
- **Loading**: the run button shows a spinner and disables itself for
  the run's duration (target: under 2s per depot scope — see Engine);
  a scope wider than one depot shows a progress note ("simulating 12
  depots...") since the 2s budget is explicitly per-depot.
- **Error**: a failed run shows an inline error banner above Results,
  not a full-page error (the rest of the page - inputs, saved scenarios
  list - stays usable).

### T5. Replay — `/twin/replay`

**Purpose**: scrub through the last 36 real months and watch the network
as it actually was, not simulated.

```
┌──────────────────────────────────────────────────────────────────────────┐
│ Replay                                                                    │
│ The last 36 months, as they actually happened                            │
│ Month: 2024-01 ●───────────────────────────────────────○ 2026-12         │
│                 [◀ Play] [▶]  speed: [1x|2x|4x]                          │
├────────────────────────────────────────────────────────────────────────┤
│ Same network graph as T1, but every node's colour/size and every line  │
│ reflect that real month's `sanchay_an_month_end_stock` and              │
│ `sanchay_an_receipts`/`sanchay_orders` state, not live/simulated data   │
├────────────────────────────────────────────────────────────────────────┤
│ Depot detail strip for the depot last clicked (median days of cover,   │
│ items with days_at_zero > 0 that month)                                 │
└──────────────────────────────────────────────────────────────────────────┘
```

- **Data source**: `sanchay_an_month_end_stock` (the only real history
  table, already populated by the B1 intake), grouped by month; the
  slider's 36 positions are its distinct `month` values.
- **Filters**: none beyond the slider itself (this is historical replay,
  not a filtered report).
- **Links**: clicking a node shows the depot detail strip below, no
  navigation away (replay is a single self-contained view).
- **Empty**: fewer than 36 months of `sanchay_an_month_end_stock` present
  (e.g. a fresh clone that hasn't run the full generator history) →
  slider spans whatever months do exist, with a note "showing N of 36
  months."
- **Loading/Error**: same pattern; the whole 36-month series is one
  `GET /sanchay/twin/replay` call (small payload - 12 depots × 36 months
  of aggregates, not every pair), not one call per slider tick.

---

## 2. Engine

One daily simulation per `(pl_number, depot_code)` pair, vectorised
across **N = 500 runs** (configurable, default 500) with a **fixed seed**
so results repeat exactly.

### Per-day state, per run

```
on_hand[run, day]           stock at close of day
open_orders[run]            list of (arrival_day, qty) not yet arrived
pending_reorder[run]        bool, true between "reorder triggered" and
                             "order placed" (same day in this engine -
                             no approval delay modeled, since baseline
                             is meant to be the policy's own promise)
```

### Demand sampling

`sanchay_forecast` gives **monthly** q10/q50/q90 for a pair's upcoming
months, not daily. The engine:

1. For the calendar month containing simulation day `d`, take that
   month's `(q10, q50, q90)` from `sanchay_forecast` (falling back to the
   latest available month if the simulation runs past the forecast
   horizon — same "hold the last known month" convention the forecasters
   already use at their own horizon edge).
2. Convert to a **daily mean and sd** using the existing normal
   approximation (`policy.py`'s `Z_BY_SERVICE_LEVEL`-style precomputed z,
   no new stats dependency): the one-sided z at the 90th percentile is
   `z90 = 1.2816`. `daily_mean = daily_rate(q50)` (reuses `policy.py`'s
   own `daily_rate()`). `daily_sd = ((q90 - q50) + (q50 - q10)) / 2 /
   z90 / 30` — averaging the upper and lower half-widths handles a
   forecast whose q10/q90 aren't symmetric around q50 without needing a
   skewed distribution family.
3. Sample `demand[run, d] ~ Normal(daily_mean, daily_sd)`, clipped at 0
   (demand can't be negative) — same normal-approximation convention
   already used for safety stock, not a new statistical model.
4. **Demand-change knob** (T4) multiplies `daily_mean` (and `daily_sd`
   proportionally) by `(1 + pct)` for the selected family, or for every
   family tagged monsoon-sensitive (open question 4 below - which
   families those are needs a source, not an assumption) if "Monsoon" is
   selected instead of a specific family.
5. **Overhaul spikes**: for a pair whose `sanchay_items.wagon_use` marks
   it as consumed during overhaul, add a one-time deterministic bump to
   `daily_mean` on the days corresponding to
   `sanchay_an_overhaul_schedule.wagons_due` for that depot/month,
   scaled by that item's historical per-wagon usage rate (same rate the
   analytics A3 seasonality work already derives, reused not
   re-derived).
6. **Fleet-change knob**: scales `daily_mean` by `(1 + pct)` for every
   `wagon_use`-marked item at the scoped depot(s), modeling more/fewer
   wagons meaning proportionally more/less consumption.

### Lead time sampling

- Baseline mean/sd come straight from `sanchay_stock_policy.lead_time_
  days` / `sd_lead_time_days` for that pair (already resolved via the
  existing `lead_time_source: purti, fallback: purchase_order` rule —
  the engine never re-derives lead time from CSVs).
- `lead_time[run] ~ Normal(lead_time_days, sd_lead_time_days)`, clipped
  at a 1-day minimum.
- **Vendor-delay knob** (T4): adds `Uniform(0, input_days)` on top of the
  sampled lead time — modeled as uniform-and-always-positive because the
  generator's own vendor behaviour is "always 0-12 days after due_on,
  never early" (confirmed in `analytics.py`'s `rollup_vendors`
  docstring), so an always-late, never-early shape matches the data the
  rest of the app already trusts, rather than a symmetric distribution
  that would also model implausibly-early deliveries.

### Open orders already in flight

An order already in `sanchay_orders WHERE status = 'open'` lands on
`due_on` plus one **independent** vendor-delay sample per run (same
`Uniform(0, input_days)` shape as above, zero when the knob is at its
default) — it is not re-sampled from the pair's general lead-time
distribution, since its promised/due dates are already known facts, not
a forecast.

### Reorder policy

Identical to the existing, already-computed `sanchay_stock_policy`
numbers — the engine is a forward simulation of the *current* policy,
not a re-derivation of it:

- When `on_hand[run, d] < reorder_point`, trigger a reorder that day
  (one trigger per pair per run until it arrives — no duplicate orders
  stacking while one is already in flight, matching `is_exception`'s own
  "already flagged" semantics).
- Reorder quantity = `aac_proposed` (the pair's already-decided proposed
  annual consumption figure, proportioned to a reasonable order size —
  exact proportioning is an open question below, not invented here).
- **Service-level knob** (T4): if set, recomputes `safety_stock` and
  `reorder_point` for the scoped criticality class using the existing
  `policy.py` formulas with the overridden service level, instead of the
  pair's currently-stored value — this is the one knob that changes the
  *policy* being simulated, everything else changes the *world* the
  existing policy responds to.
- **Transfers on/off** (T4): when on, a depot below its reorder point
  with another depot holding `surplus_at_donor` for that pair is
  satisfied by a transfer (arriving the same way an in-transit transfer
  already does in the real app - immediate for the baseline, since the
  simulator isn't modeling transfer lead time separately; this is an
  open question below) instead of a vendor order; when off, every need
  becomes a vendor order regardless of surplus elsewhere.

### Outputs

Per pair, per day, across the N runs: `p10`, `p50`, `p90` of `on_hand`,
and `stockout_probability = count(on_hand == 0) / N`. Aggregated to
depot-level and network-level for T1/T2/T4's summary cards the same way
`sanchay_an_inventory` aggregates pair-level rows to depot bands today.

### Staying under 2 seconds for one depot

- **Vectorised, not per-pair-looped**: every pair at a depot (~235
  pairs/depot on average) and all 500 runs share one `numpy` array per
  quantity (`demand`, `lead_time`, `on_hand`), shaped `(pairs, runs,
  days)` — sampling and the day-by-day `on_hand` update are array
  operations across all three axes at once, not a Python loop per pair
  or per run. Day-by-day is still a Python loop (state depends on the
  previous day), but each iteration is one vectorised array op across
  every pair and run simultaneously, not `pairs × runs` scalar ops.
- **Precomputed baseline**: the *default-inputs* simulation (no T4
  overrides) is computed once per depot right after every weekly run
  (same hook point as the analytics rollup — a plain function call
  after `workflow.run(...)` in `create_run`, not a new `@step`) and
  stored in `sanchay_twin_baseline_daily`. T1/T2/T3/T5 read this
  precomputed table and never simulate on request — only T4's "Run
  scenario" button triggers a live simulation, scoped to whatever depot/
  family the scenario's scope narrows it to (an "all depots" scenario is
  explicitly out of the 2s budget — see T4's loading-state note above).
- **90 vs 180 days**: 180-day runs cost roughly 2× the day-loop
  iterations of 90-day runs for the same pair/run count; the 2s budget is
  stated for 90 days at the default depot scope, with 180-day runs
  expected (not yet measured) to land near 3-4s given the array
  operations dominate over the day-loop's fixed overhead — to be
  confirmed in TV1 below, not asserted here.

---

## 3. Tables, endpoints, scenarios, rights

### Tables (`sanchay_twin_*`)

```sql
-- One row per pair per simulated day, for the precomputed baseline
-- (90-day horizon always kept; 180-day recomputed as a second pass
-- only for pairs a T3 view actually requests past day 90, to avoid
-- doubling storage for every one of 2,840 pairs by default).
CREATE TABLE IF NOT EXISTS sanchay_twin_baseline_daily (
    pl_number TEXT NOT NULL, depot_code TEXT NOT NULL, day INTEGER NOT NULL,
    p10 REAL NOT NULL, p50 REAL NOT NULL, p90 REAL NOT NULL,
    stockout_probability REAL NOT NULL,
    PRIMARY KEY (pl_number, depot_code, day)
);

-- One row per pair, the engine's own summary (median stockout day,
-- P(stockout in 90d)) so T2's risk table doesn't scan 90 daily rows
-- per pair just to sort by soonest stockout.
CREATE TABLE IF NOT EXISTS sanchay_twin_baseline_summary (
    pl_number TEXT NOT NULL, depot_code TEXT NOT NULL,
    stockout_probability_90d REAL NOT NULL,
    median_stockout_day INTEGER,          -- NULL if p50 never hits 0 in 90d
    donor_depot TEXT,                     -- same style as sanchay_an_inventory.needy_depot
    computed_at TEXT NOT NULL,
    PRIMARY KEY (pl_number, depot_code)
);

-- A saved what-if scenario: inputs + a snapshot of its results (not
-- re-run live every time it's listed/compared - re-running on every
-- list view would defeat the 2s-per-run budget for a "compare two"
-- view touching several saved scenarios at once).
CREATE TABLE IF NOT EXISTS sanchay_twin_scenario (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    created_by TEXT NOT NULL,             -- actor email, same convention as sanchay_proposal
    created_at TEXT NOT NULL,
    scope_depot TEXT,                     -- NULL = all depots
    scope_family TEXT,                    -- NULL = all families
    vendor_delay_days REAL NOT NULL DEFAULT 0,
    demand_change_pct REAL NOT NULL DEFAULT 0,
    demand_change_target TEXT NOT NULL DEFAULT 'all',   -- a family name, 'monsoon', or 'all'
    fleet_change_pct REAL NOT NULL DEFAULT 0,
    service_level_overrides_json TEXT NOT NULL DEFAULT '{}',  -- {"safety": 0.99, ...}
    transfers_on INTEGER NOT NULL DEFAULT 1,
    seed INTEGER NOT NULL                 -- the run's own seed, stored for exact repeatability
);

-- The saved scenario's result snapshot - summary metrics only
-- (stockout-days/items-at-risk/cost-now/wagons-held, baseline and
-- scenario each), not the full per-pair-per-day table, so comparing
-- two saved scenarios is a cheap read.
CREATE TABLE IF NOT EXISTS sanchay_twin_scenario_result (
    scenario_id INTEGER PRIMARY KEY REFERENCES sanchay_twin_scenario(id),
    stockout_days_baseline REAL NOT NULL, stockout_days_scenario REAL NOT NULL,
    items_at_risk_baseline INTEGER NOT NULL, items_at_risk_scenario INTEGER NOT NULL,
    cost_now_baseline REAL NOT NULL, cost_now_scenario REAL NOT NULL,
    wagons_held_baseline INTEGER NOT NULL, wagons_held_scenario INTEGER NOT NULL
);
```

### Endpoints

All under `/sanchay/twin`, same `X-Role`/`X-Depot` rights convention as
every other router in `api.py` (`current_identity` dependency).

```
GET /sanchay/twin/network
  ?family=&criticality=
  → { nodes: [{depot_code, name, days_of_cover_median, stock_value, band}],
      transfers: [{from_depot, to_depot, qty, eta}],
      vendor_shipments_by_depot: [{depot_code, count, value}],
      stat_cards: {depots_at_risk, transfers_in_flight, vendor_pos_in_flight, items_checked} }

GET /sanchay/twin/depot/{code}
  ?horizon=90|180&family=&criticality=&sort=
  → { depot_code, name, stat_cards: {items_at_risk, likely_stockouts,
      median_stockout_day, transfers_available},
      stockouts_by_week: [{week, count}],
      table: {total, page, page_size, rows: [{pl_number, description, family,
        on_hand, stockout_probability, likely_stockout_date, donor_depot}]} }

GET /sanchay/twin/item/{pl}/{depot}
  ?horizon=90|180
  → { pl_number, depot_code, description,
      path: [{day, p10, p50, p90}],
      stockout_by_week: [{week, probability}],
      arrivals: [{day, qty, source: "open_order"|"transfer"}],
      overhaul_spikes: [{day, extra_demand}],
      reorder_point, stat_cards: {stockout_probability_90d, median_stockout_day},
      proposal_comparison: {proposal_id, shifted_stockout_day} | null }

POST /sanchay/twin/scenarios/run
  body: { scope: {depot, family}, vendor_delay_days, demand_change_pct,
          demand_change_target, fleet_change_pct,
          service_level_overrides, transfers_on }
  → { baseline: {stockout_days, items_at_risk, cost_now, wagons_held},
      scenario: {stockout_days, items_at_risk, cost_now, wagons_held},
      path_sample: [{day, p10_baseline, p50_baseline, p90_baseline,
                     p10_scenario, p50_scenario, p90_scenario}] }
      # path_sample scoped to one depot/item, for the preview chart -
      # a true "all depots" path isn't returned (not useful at this
      # resolution and far over the per-run payload budget)

POST /sanchay/twin/scenarios
  (controlling_officer or admin only)
  body: { name, ...same inputs as /scenarios/run, result: {...} }
  → { id, name, created_at }

GET /sanchay/twin/scenarios
  → { rows: [{id, name, created_by, created_at, scope_depot, scope_family}] }

GET /sanchay/twin/scenarios/{id}
  → { ...scenario row, result: {baseline: {...}, scenario: {...}} }

GET /sanchay/twin/replay
  → { months: ["2024-01", ..., "2026-12"],
      by_month: {"2024-01": {nodes: [...], depots_with_stockouts: [...]}, ...} }

POST /sanchay/twin/refresh
  (stores_officer or controlling_officer, same gate as
  POST /sanchay/analytics/refresh) → { refreshed_at, pairs_simulated, seconds }
```

### Rights

Same pattern as `_effective_depot()` (`api.py`) — not a new rights
model:

- `GET /twin/network`, `GET /twin/replay`: unrestricted (network-wide
  views; a `stores_officer` sees the whole network the same way they can
  already see every depot's Analytics figures via `depot=` filters
  today, nothing in the real app currently hides other depots' existence
  from a stores officer - only *decide* rights are depot-scoped).
- `GET /twin/depot/{code}`, `GET /twin/item/{pl}/{depot}`: a
  `stores_officer` with `X-Depot` is pinned to their own depot exactly
  like analytics — requesting another depot's `{code}` redirects to
  their own (same 403-avoiding pattern as `_effective_depot`, not a 403,
  since view rights are otherwise unrestricted elsewhere in the app).
- `POST /twin/scenarios/run`: any role may run an interactive (unsaved)
  scenario; a `stores_officer`'s scope is force-pinned to their own
  depot (can't scenario-test another depot), a `controlling_officer`'s
  scope is whatever they choose.
- `POST /twin/scenarios` (save): `controlling_officer` or `admin` only —
  matches the task's explicit instruction ("Controlling officer can save
  scenarios"). A `stores_officer` can run but not save, same shape as
  `require_admin`'s existing dependency pattern, as a new
  `require_stores_or_controlling`-style dependency restricted further to
  controlling+admin only (name TBD at build time).
- `GET /twin/scenarios*`: unrestricted read (same "anyone can view"
  convention as proposals).

### The sandbox rule

**A scenario never writes to `sanchay_proposal`, `sanchay_stock_policy`,
or any table a real officer decision reads.** `sanchay_twin_scenario`/
`sanchay_twin_scenario_result` are the only tables a scenario run
touches; `sanchay_twin_baseline_daily`/`_summary` are written only by
the post-weekly-run hook and the refresh endpoint, never by a scenario
run. The service-level knob's recomputed `safety_stock`/`reorder_point`
exist only inside that scenario's own simulation run and result
snapshot — they are never written back to the real
`sanchay_stock_policy` table under any circumstance. This mirrors the
existing "the twin models the world, decisions still go through
proposals" split the task description implies, and is the one rule
every TB/TV task below must preserve.

---

## 4. Validation plan

### Backtest against the last 6 months

1. Start the engine from `sanchay_an_month_end_stock`'s row for the
   month 6 months before the dataset's `as_of` date, as each pair's
   `on_hand` at day 0 (instead of today's live `on_hand`).
2. Run the engine forward 180 days using the **forecast that would have
   been available at that starting month** (not today's) - the same
   `sanchay_forecast` rows for those months, since the forecaster is
   already re-run fresh each week and this backtest isn't re-deriving a
   point-in-time forecast, an acknowledged simplification logged as an
   open question below, not silently assumed away.
3. Compare:
   - **Calibration**: for each pair-month, does the actual realized
     stock (from `sanchay_an_month_end_stock`'s real rows for those
     later months) fall inside the simulated p10-p90 band roughly 80% of
     the time across all pairs (an 80% band should contain the real
     value ~80% of the time - too narrow or too wide a band both show up
     here).
   - **Stockout recall**: for every pair-month where
     `days_at_zero > 0` really happened, was that week's simulated
     `stockout_probability` meaningfully elevated (e.g. above a
     threshold TBD by looking at the actual distribution, not assumed) -
     same recall-style check `test_stockout_recall.py` already does for
     the forecasters, reused as a pattern not duplicated as new
     infrastructure.
4. Report: a `docs/sanchay/twin/BACKTEST.md` with the calibration
   percentage, stockout recall, and a short table of the worst 5
   pair-months by band-miss, in the same spirit as
   `docs/sanchay/analytics/CROSSCHECK.md`'s honest-gap reporting (log a
   real gap rather than loosen the check to force a pass).

### Hand-worked unit tests, one pair

- Pick one pair with a stable, well-understood pattern (the existing
  "hero" pair `3010 2217`/WD-A already used throughout the app's own
  tests) and hand-compute, for a tiny fixed scenario (e.g. 10 runs, 5
  days, a made-up `q10/q50/q90` and `lead_time_days`/`sd_lead_time_days`):
  - the daily mean/sd conversion from q10/q50/q90 (arithmetic, checkable
    by hand)
  - that a reorder triggers on the exact day `on_hand` first drops below
    `reorder_point` (a deterministic check once demand is fixed, not
    sampled, for this one test)
  - that an order lands on `due_on + sampled_delay`, no earlier
  - that `stockout_probability` on a given day equals the hand-counted
    fraction of the 10 runs whose `on_hand` is exactly 0 that day

### Repeatability

- Same seed, same inputs, twice → byte-identical
  `sanchay_twin_baseline_daily` rows (same convention as
  `test_golden_tape.py`'s byte-for-byte replay check) - this is the
  single test that would catch an accidental source of nondeterminism
  (dict iteration order, an unseeded second RNG, float summation order
  across platforms) before it ever reaches a saved scenario a
  controlling officer relies on.
- Different seed, same inputs → results within a stated tolerance of
  each other (e.g. stockout-day counts shouldn't swing by more than a
  few percent run-to-run at N=500) - a sanity check that N=500 is
  actually enough runs for stable summary statistics, not just fast.

---

## 5. Task lists

### Backend

- **TB1** `sanchay_twin_*` tables in `store.py`'s `SCHEMA`. Done when:
  tables exist, `reset_schema()` recreates them like every other
  `sanchay_*` table, ruff clean.
- **TB2** Engine core (`accelerators/sanchay/wayam_sanchay/twin.py`):
  demand/lead-time sampling, the day-by-day vectorised loop, reorder
  triggering, stockout probability. Done when: the hand-worked single-
  pair test (Validation §4) passes and a 90-day/500-run/one-depot
  timing test is under 2s on this machine.
- **TB3** Baseline precompute hook: call after `workflow.run(...)` in
  `create_run` (same pattern as the analytics rollup hook) + `POST
  /sanchay/twin/refresh`. Done when: a weekly run populates
  `sanchay_twin_baseline_daily`/`_summary` for every pair with no manual
  step, and `POST /refresh` does the same on demand.
- **TB4** `GET /twin/network`, `/twin/depot/{code}`, `/twin/item/{pl}/
  {depot}`, `/twin/replay` — read-only, reading only precomputed tables
  (never simulating inline). Done when: each returns the shape above,
  p95 under 300ms (same bar as every analytics GET), rights applied per
  §3.
- **TB5** `POST /twin/scenarios/run` — live simulation with T4's knobs
  applied on top of the baseline sampling. Done when: a one-depot run
  with default inputs reproduces the precomputed baseline's summary
  numbers within sampling noise, and a non-default run visibly shifts
  them in the expected direction (more vendor delay → more stockout
  days, never fewer).
- **TB6** `POST /twin/scenarios` (save, rights-gated), `GET /scenarios`,
  `GET /scenarios/{id}`. Done when: a saved scenario's stored seed
  reproduces its stored result exactly on re-run (repeatability check,
  §4), and a `stores_officer` save attempt is rejected per §3's rights.
- **TB7** Tests: hand-worked single-pair test, repeatability test
  (same seed twice / different seed tolerance), every endpoint's shape/
  filter/rights/empty-filter/p95 tests (same checklist shape as
  Analytics' B7). Done when: all pass in `/tmp/sanchay-verify`
  (never in this checked-out copy), ruff clean.
- **TB8** Backtest script + `docs/sanchay/twin/BACKTEST.md` (Validation
  §4). Done when: the report exists with real numbers and an honest
  verdict (pass, or a logged gap), not a loosened check forced to pass.

### Frontend

- **TF1** Network graph primitive (`web/src/components/ui/charts/
  NetworkGraph.tsx`) — fixed schematic 12-node layout, coloured/sized
  nodes, solid/dashed edges, accessible (`role="img"` + `sr-only` data
  table, same convention as every existing chart primitive). Done when:
  T1 and T5 both render real data through it with zero console errors.
- **TF2** Sidebar `TWIN` nav group (icon names confirmed against
  `web/src/components/ui/icons.tsx` at build time, not guessed here),
  5 items routing to `/twin/{network,depot,item,simulate,replay}` (depot/
  item routes parameterised, not direct sidebar links). Done when: every
  twin page is reachable from the sidebar with working active-state
  highlighting (same as the existing Analytics group).
- **TF3** T1 Network twin page. Done when: wireframe above is
  implemented, filters URL-kept, node click navigates to T2, loading/
  empty/error states match the spec above.
- **TF4** T2 Depot twin page. Done when: same, plus sortable risk
  table and donor-depot links.
- **TF5** T3 Item twin page, including "Compare with proposal". Done
  when: p10/p50/p90 band renders, arrival/overhaul markers show at the
  right days, compare-with-proposal overlay only appears when a
  proposal actually exists for that pair.
- **TF6** T4 What-if simulator: inputs, run, results-vs-baseline,
  save/name, compare-two side-by-side. Done when: every input knob in
  the wireframe is wired to `POST /scenarios/run`, save is hidden/
  disabled for a `stores_officer` (matching TB6's server-side rights,
  not just a client-side hide), and comparing two saved scenarios
  renders both results columns + the overlay chart.
- **TF7** T5 Replay page with the 36-month slider (play/pause/speed is
  a nice-to-have, not gating - the slider itself dragging to any month
  is the done-when bar). Done when: scrubbing the slider updates the
  network graph and depot detail strip from real historical data only.
- **TF8** Screenshot sweep (`ANALYTICS_ONLY`-style flag extended or a
  new `TWIN_ONLY` one) + a short visual-consistency note, same
  convention as Analytics' Q4 check.

### Verification

- **TV1** Timing: confirm the stated "under 2s per depot, 90 days,
  N=500" budget on this machine, and measure (don't assume) the 180-day
  cost - log both in `docs/sanchay/twin/PERFCHECK.md`, same shape as
  `PERFCHECK.md` for Analytics.
- **TV2** Backtest report (TB8's output) reviewed and summarised in the
  same doc, with the worst-5 pair-months table.
- **TV3** Repeatability: same-seed-twice byte-identical check, and a
  different-seed tolerance check, both automated as pytest, not just
  run by hand once.
- **TV4** e2e (Playwright): T1 loads and a node click navigates to T2;
  T2's depot filter/sort narrow the table; T3 renders a band and (for a
  pair with a real open proposal) the compare overlay; T4's full
  run-save-compare flow against a sandboxed test scenario, asserting
  `sanchay_proposal`/`sanchay_stock_policy` are byte-unchanged before
  vs after (the sandbox rule, directly tested, not just asserted in
  prose); T5's slider changes the rendered month. Done when: all green
  against 3020/8020, same bar as every prior e2e suite in this repo.
- **TV5** Rights: a `stores_officer` is pinned to their own depot on
  every twin GET and can't save a scenario (403); a `controlling_officer`
  is unrestricted and can save — same shape as
  `scripts/analytics_rightscheck.py`, reused as a pattern.

---

## 6. Open questions for my manager

1. **Reorder quantity in the simulation.** The real app's reorder
   quantity comes from `planner.py`'s priced transfer/demand options
   (net need, Sankalp pricing, pack-size rounding) — a fuller
   decision process than "reorder up to `aac_proposed`." Should the
   engine call into the real planner logic for each simulated reorder
   (slower, exactly consistent with real proposals) or use a simplified
   fixed-quantity rule (faster, approximate)? This doc assumed the
   simplified rule to hit the 2s budget, but hasn't measured whether the
   real planner logic would actually blow that budget - it might not.

2. **Transfer lead time in the simulation.** The engine currently
   treats an available donor-depot transfer as arriving immediately
   (no transit days modeled), while a vendor order always has a sampled
   lead time. Is that the right simplification, or does a transfer need
   its own (presumably shorter, less variable) lead-time distribution -
   and if so, from what real data (no transfer-transit-time column
   exists in any current table)?

3. **Forecast re-derivation for the 6-month backtest.** The backtest
   plan (§4) reuses whatever `sanchay_forecast` rows exist today for the
   months in question, rather than re-running the forecasters as they
   would have run with only the data available 6 months ago. This is
   simpler but means the backtest isn't a true "would this have worked
   in real time" test - it's closer to "does the engine reproduce
   history given the forecast we have now." Is that an acceptable first
   version, or does the backtest need the forecasters re-run from a
   6-months-ago snapshot of the data?

4. **Which families (or items) are "monsoon-sensitive."** T4's demand-
   change knob offers "by Family or Monsoon" per the task description,
   but no table in this schema tags any family or item as monsoon-
   related - `sanchay_items.family` is a parts taxonomy (Bearings, Brake
   gear, ...), not a seasonality tag, and A3's own seasonality index
   (`sanchay_an_consumption`) is a derived number, not a monsoon flag.
   Should "Monsoon" apply a flat percentage to every family (simplest),
   to families whose A3 seasonality index peaks in the monsoon months
   (derivable from existing data, more "real" but needs a defined
   threshold), or is there a planned data source for this that doesn't
   exist yet?

5. **180-day horizon storage cost.** Precomputing and storing 180 days
   of `p10/p50/p90`/`stockout_probability` for all 2,840 pairs after
   every weekly run roughly doubles `sanchay_twin_baseline_daily`'s row
   count versus 90 days alone. This doc's design only precomputes 90
   days by default and computes 180 on demand for whichever pair a T3
   view actually requests past day 90 (not cached). Is that an
   acceptable tradeoff, or should 180 days be precomputed for every pair
   up front regardless of the extra storage/compute?

6. **Scenario retention.** No limit or expiry is specified for
   `sanchay_twin_scenario` rows. Should saved scenarios be capped (per
   user, or in total), or expire after some time, to keep the table from
   growing unbounded the way `sanchay_proposal`/`sanchay_audit_log`
   already do deliberately not cap (the task description doesn't
   mention a cap and this doc hasn't assumed one)?
