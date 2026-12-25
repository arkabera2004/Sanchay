# Analytics data audit (0.3)

For every input the six analytics pages need: which CSV holds it, whether
Data Intake (`store_reference_tables`/`COLUMN_MAPS` in
`accelerators/sanchay/wayam_sanchay/analysis.py`) already stores it, and the
table/columns involved. Checked against this copy's `var/sanchay.db` (2,840
pairs, 12 depots) and the generator's CSVs in `data/sanchay/`.

| Input the plan needs | CSV | Rows | Stored by Data Intake today? | Table / columns |
|---|---|---|---|---|
| Month-end stock (A1 stock value over time, non-moving/surplus bands) | `imms_stock_monthend.csv` (`pl_number,depot_code,month,on_hand,days_at_zero`) | 102,241 | **Partial** — `demand_profiler` reads this file transiently to get `days_at_zero` per month (for stockout repair) but never persists `on_hand`. No `sanchay_*` table holds month-end stock. | **Gap** — needs a new table (B1) |
| Receipts / delivered dates (A4 real lead time, A1/A5 "did it land") | `imms_receipts.csv` (`po_no,pl_number,depot_code,received_on,qty`) | 20,290 | **No** — not in `COLUMN_MAPS` at all. | **Gap** — needs a new table (B1) |
| Promised dates (A4 vendor promise-vs-actual, A5 overdue) | `ireps_orders.csv` `promised_on` | 9,646 | **Yes** | `sanchay_orders.promised_on` |
| Current due date (A5 ageing/overdue; can differ from `promised_on` — 1,905/9,646 rows do) | `ireps_orders.csv` `due_on` | 9,646 | **Yes** | `sanchay_orders.due_on` |
| Order status (A5 open/closed funnel) | `ireps_orders.csv` `status` | 9,646 | **Yes** | `sanchay_orders.status` (`open`/`closed`) |
| Fleet holdings (A3 issues-per-100-wagons) | `fleet_holdings.csv` (`depot_code,month,wagons_based`) | 577 | **No** — not in `COLUMN_MAPS`. `sanchay_depots.wagons_based` only has the *current* figure, not history. | **Gap** — needs a new table (B1) |
| Overhaul schedule (referenced by A6/twin; not a direct A1–A6 KPI input but requested in the audit scope) | `overhaul_schedule.csv` (`depot_code,month,wagons_due`) | 577 | **No** — not in `COLUMN_MAPS`. | **Gap** — needs a new table (B1) |
| Unit rates (money conversion on every page) | `items.csv` `unit_rate_rs` | 260 | **Yes** | `sanchay_items.unit_rate_rs` |
| `demand_monthly` (A1 non-moving/slow-moving, A3 trends, A3 movers) | `imms_issues.csv` via `demand_profiler` | 1,203,039 issue rows → 2,840×36 monthly rows | **Yes** | `sanchay_demand_monthly(pl_number, depot_code, month, qty_raw, qty_cleaned, ...)` |
| Profile level shifts (A3 "level shifts detected") | computed in `demand_profiler` from `udm_ledger.csv` | — | **Yes** | `sanchay_profile.level_shift_detected/level_shift_pct/level_shift_note` |
| Proposals + reasons (A5 funnel, A6 decisions) | computed by `recoupment_planner`/`decisions.py` | — | **Yes** | `sanchay_proposal`, `sanchay_proposal_reason`, `sanchay_proposal_option`, `sanchay_proposal_comment` |
| Backtest (A6 Sanchay vs AAC) | computed by `forecaster` | — | **Yes** | `sanchay_backtest(pl_number, depot_code, month, actual, forecast, aac_baseline)` — already exposed via `GET /sanchay/accuracy` and its `backtest_accuracy()` helper |
| Items / criticality / family / vendor_group (filters on every page) | `items.csv` | 260 | **Yes** | `sanchay_items` |
| Item-depot pairs (pattern, AAC on record) | `item_depot.csv` | 2,840 | **Yes** | `sanchay_item_depot` |
| Depots (names, current wagon count) | `depots.csv` | 12 | **Yes** | `sanchay_depots` |
| Vendors (group, reliability, lead time stats) | `vendors.csv` | 180 | **Yes** | `sanchay_vendors` |
| Stock policy (days of cover, reorder point, exception tags — A1 bands, A5 at-risk) | computed by `stock_policy`/`cover_monitor` | 2,840 | **Yes** | `sanchay_stock_policy` |

## Gaps found (feed into B1)

1. **Month-end stock** — `imms_stock_monthend.csv` is read but discarded after
   extracting `days_at_zero`; `on_hand` per month never reaches a table. A1's
   36-month stock-value line chart and A1's non-moving/surplus bands over
   time both need it.
2. **Receipts** — `imms_receipts.csv` isn't read by Data Intake at all. A4's
   real lead time (`received_on − ordered_on`) and A1/A5's "did the order
   actually land" checks both need it. A PO can have several receipt rows
   (partial deliveries) — every PO in the sample has more than one receipt
   row, so "delivered" must be read as the PO's last receipt date / total
   received qty, not a single row.
3. **Fleet holdings** — `fleet_holdings.csv` (monthly `wagons_based` per
   depot) isn't read; `sanchay_depots.wagons_based` only has the current
   figure. A3's "issues per 100 wagons" needs the fleet size for the same
   month as the issues being normalised, not today's figure.
4. **Overhaul schedule** — `overhaul_schedule.csv` isn't read. Not a direct
   A1–A6 KPI input (Part 4's digital twin needs it), but the audit's scope
   named it explicitly, so it's picked up in the same intake pass as the
   other three to avoid a second migration later.

## Other things found while auditing (feed into DESIGN.md's open questions)

- **Rights**: the existing `Identity`/`ROLES` model
  (`accelerators/sanchay/wayam_sanchay/api.py`) only has
  `stores_officer`, `controlling_officer`, `admin`, `view_only` — there is
  no `depot_officer` role anywhere in the codebase. The existing pattern for
  "officer restricted to their own depot" is `stores_officer` + a matching
  `X-Depot` header (see `_proposal_rights`), not a separate role. B6/V4 will
  follow that existing pattern rather than inventing a new role.
- **VED mapping**: `sanchay_items.criticality` already has exactly the four
  values the plan expects (`safety`, `vital`, `essential`, `desirable`), so
  V = safety+vital, E = essential, D = desirable maps cleanly with no new
  data.
- **ABC/VED, non-moving/slow-moving thresholds**: none of these exist in
  `data/sanchay/policy.json` yet — B2 adds them there (settable, matching
  the file's existing `{"value": ..., "source": ...}` shape).
- **Accuracy reuse**: A6's "Sanchay vs AAC" panel can reuse
  `backtest_accuracy()` and `GET /sanchay/accuracy`'s own `sanchay_backtest`
  read directly — no new backtest logic needed.
- **Scale**: `imms_stock_monthend.csv` is 102,241 rows (2,840 pairs × 36
  months) and `imms_issues.csv` is 1.2M rows — both already read in full by
  existing steps (`demand_profiler`), so the new intake step follows the
  same per-row-dict pattern already used elsewhere in `analysis.py` rather
  than loading anything into pandas (no new dependency).
