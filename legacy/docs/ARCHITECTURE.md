# Architecture

## Overview

Sanchay is a read-only intelligence layer beside CRIS's existing systems (iMMS, UDM, IREPS, fleet schedules). It never touches live transaction tables — a nightly-extract stand-in (`seed.py`) populates source tables, six agents compute forecasts/policy/exceptions/proposals from them, and a stores officer approves or rejects what the agents propose. Nothing is ordered or moved without that approval; Phase 2's iMMS write-back is stubbed behind a feature flag (`DEMAND_PROPOSAL_WRITE_ENABLED`, default off).

```
seed.py (synthetic iMMS/UDM/IREPS/fleet extracts)
        │
        ▼
┌─────────────────────────── orchestrator.py ───────────────────────────┐
│  A01 Intake → A02 Profiler → A03 Forecaster → A04 Policy                │
│                                                  │                       │
│                                                  ▼                       │
│                                   A05 Cover Monitor → A06 Recoupment    │
└──────────────────────────────────────────────────────────────────────┘
        │                                                  │
        ▼                                                  ▼
   agent_runs / node_runs                          exceptions / proposals
   (one row per @node call,                         (officer decides via
    per orchestrator run)                            /proposals/{id}/decision)
        │
        ▼
   FastAPI (sanchay/api/main.py) ── REST JSON ──► Next.js frontend
```

## Backend

- **Models** (`sanchay/models.py`): source-data tables (`items`, `depots`, `vendors`, `stock_positions`, `issues`, `receipts`, `purchase_orders`, `lead_time_observations`, `fleet_plans`, `aac_records`) and agent-output tables (`item_profiles`, `forecasts`, `policies`, `exceptions`, `proposals`, `agent_runs`, `node_runs`, `audit_log`).
- **Agents** (`sanchay/agents/a01..a06`): each node is a plain function wrapped by `@node("Agent N", "Node name")` (`sanchay/node.py`), which logs one `NodeRun` row per call. Nodes run once per orchestrator run over the whole batch of item-depot pairs — not once per pair — so `node_runs` stays at 40 rows per run, matching the Agent runs screen.
- **Orchestrator** (`sanchay/orchestrator.py`): `run_weekly()` runs A01→A06; `run_daily()` re-runs A05→A06 against the forecasts/policies already on record. Both are exposed via the CLI (`python -m sanchay run --weekly|--daily`) and the API (`POST /runs/weekly|daily`).
- **Purti / Sankalp stubs** (`sanchay/purti.py`, `sanchay/sankalp.py`): lead-time statistics and scenario pricing, standing in for the sibling modules the real system would call.
- **Rule book** (`sanchay/rules/rulebook.toml`, read via stdlib `tomllib`): every policy constant (service levels, coverage periods, NPQ caps, ABC thresholds, transfer donor margin, etc.) lives here with a `status` (`official`/`assumed`/`to_verify`) and a source citation, not hardcoded in agent code. `GET /rules` serves it; `Policy`/`Proposal` rows store which `rule_ids` produced them. See `docs/DECISIONS.md` (Round 4 R1) for which rules are still `to_verify` (their cited source URLs 404'd).
- **Forecasting** (`sanchay/agents/a03_forecaster.py`): a rolling-origin backtest (`statsforecast.cross_validation`, h=1, up to 12 windows) picks a winner per item-depot pair from `SeasonalNaive`/`AutoETS`/`ADIDA` (every series) plus `CrostonClassic`/`TSB` (lumpy series only), scored by MASE with WAPE as a fallback when MASE's scale is undefined. Every candidate's score is stored (`Forecast.candidate_scores`); confidence is "low" when the winning MASE > 1. Items with under 12 months of history fall back to analog averaging (same category + criticality). Forecasts store 12 monthly rows (p10/p50/p90) per item-depot, not just the next month — `GET /items/{pl}/depots/{depot}/forecast` reads them back; `Policy.proposed_aac` is the real sum of the 12 p50s.
- **ABC/D classification and exception priority** (`sanchay/agents/a02_profiler.py`, `a05_cover.py`): items are classified A/B/C/D by cumulative annual issue value (`unit_price × last-12-months issues`), which sets their coverage period (`coverage_A/B/C` rules). Exception priority comes from real lead-time/coverage math (`classify_priority`) — critical if days of cover is under the lead-time mean (or, for vital/"safety" items, under the `safety_item_nil_rule` floor), not a fixed day cutoff.
- **Data-quality detection** (`sanchay/agents/a02_profiler.py`): outliers are found via a MAD-based modified z-score (threshold 3.5) and stockout gaps via real `StockPosition` zero-readings — not a ground-truth flag. `Issue.injected_fault` exists only as test-only ground truth for measuring detector recall.
- **Policy math**: `safety_stock = z·√(LT_mean·σd² + daily_rate²·LT_std²)` with `z` derived exactly from each criticality's service level via `NormalDist().inv_cdf`; `reorder_point = safety_stock + daily_rate·LT_mean`. Demand-proposal quantities use the NPQ formula (`compute_npq`, "derived from ECR SI 136"): `(lead time + ABC-class coverage period)·daily_rate + safety_stock − on_hand − dues`, capped by `npq_cap_AB`/`npq_cap_C` (against real 3-year max consumption) or `new_item_first_buy` for new items. Transfers (`surplus_elsewhere`) require the donor depot to keep its reorder point plus `transfer_donor_margin` after sourcing. Recoupment quantities round to the nearest 100 units.
- **Real-data readiness** (`sanchay/importer.py`, `sanchay/benchmark.py`): `python -m sanchay import --dir <folder>` validates and loads real CSVs by natural key (see `docs/DATA_CONTRACT.md`), writing `import_report.json`; `python -m sanchay benchmark carparts` runs the same model-selection machinery against 2,674 real intermittent series from the Monash car-parts dataset (`docs/BENCHMARK.md`). `Settings.data_mode` (`synthetic`/`benchmark`/`cris`) is reported by `GET /data-status` and never mixes real/benchmark data with the synthetic demo.
- **API** (`sanchay/api/main.py`): FastAPI app, all endpoints listed in the README, CORS from `settings.cors_origins`.
- **Ask Bodham** (`sanchay/bodham.py`): a deterministic template answerer that matches a PL number or keyword and links the records it used; upgrades to a real Anthropic call when `ANTHROPIC_API_KEY` is set, falling back to the template on any error so the app always works without a key.

## Frontend

- Next.js App Router, TypeScript, Tailwind CSS v3. Dark-mode-only design system ported from Vakyam's actual `tokens.css` (reference → semantic 2-tier tokens, Michroma + Geist self-hosted fonts, Font Awesome icon registry) — see `docs/DESIGN-REFERENCE.md`.
- `lib/api.ts`: typed fetch client, base URL from `NEXT_PUBLIC_API_URL`.
- `components/ui/`: shared primitives (Button, Card, Panel, FilterChip, StatusBadge, MetricCard, DataTable, Drawer, Dropdown, Skeleton, EmptyState, IllustrativeDataBadge).
- `components/shell/`: `AppShell`, dark icon-only `Sidebar` (desktop), `MobileTabBar` (mobile), route-aware active states.
- Each screen under `app/` is a client component fetching from the API directly (no server-side data layer) — straightforward for this scale, with loading/error/empty states on every screen.

## Data flow for a single item-depot pair

1. `seed.py` writes its stock position, issue history, purchase orders, and lead-time observations.
2. A02 cleans the issue history (MAD z-score outlier detection + real stockout-gap cross-referencing), classifies its demand pattern, and classifies the item A/B/C/D by annual issue value.
3. A03 backtests SeasonalNaive/AutoETS/ADIDA (+ CrostonClassic/TSB for lumpy series) and stores the winning 12-month forecast (p10/p50/p90 per month) plus every candidate's score as `Forecast` rows.
4. A04 computes safety stock, reorder point, and proposed AAC (sum of the 12 monthly p50s) from that forecast plus lead-time stats and the rule book, storing a `Policy` row with the `rule_ids` it used.
5. A05 compares current stock (plus any dues arriving before stockout) against the reorder point; if below it, raises an `Exception` with a priority from real lead-time/coverage math (`classify_priority`).
6. A06 computes the NPQ (lead time + ABC coverage period, safety stock, capped by annual consumption or new-item rules), looks for a same-item depot with surplus above its reorder point *plus* the donor margin to source a transfer from, and raises `transfer`/`demand` `Proposal` rows (each with its `rule_ids`) for whatever the transfer can't cover, priced with 2-3 Sankalp scenarios.
7. The stores officer approves/changes/rejects via the API, which writes an `AuditLog` row and updates the proposal's status — the frontend reflects this immediately.

## Known limitations (see docs/DECISIONS.md for the full list)

- All demo data is synthetic and labeled "Illustrative data" throughout the UI; real data comes in only via `python -m sanchay import` (`DATA_MODE=cris`) or the car-parts benchmark (`DATA_MODE=benchmark`), never mixed with the synthetic catalog.
- Forecasts are versioned but there's no scheduled nightly trigger — runs are manual (CLI or the "Run weekly/daily" buttons on the Agent runs screen).
- Vendor-to-depot resolution depends on a `PurchaseOrder` existing for that pair; an item-depot with no PO history falls back to an arbitrary vendor's lead-time stats.
- Proposal quantities always round to the nearest 100 units regardless of item scale.
- 11 of the 19 rule-book entries are `status = "to_verify"`, not `"official"` — every SECR/ECR source PDF cited in the master prompt returned HTTP 404 when actually opened (checked via WebFetch and `curl`): `aac_baseline`, `coverage_A/B/C`, `recoupment_methods`, `aac_review_annual`, `npq_cap_AB/C`, `new_item_first_buy`, `udm_stock_counted`, `safety_item_nil_rule`. `GET /rules` reports each one's status and the exact source URL that failed; see `docs/DECISIONS.md` (Round 4 R1).
- "UDM stock above 2 months" (`udm_stock_counted`) is recorded in NPQ's `rule_ids` but not separately subtracted — the schema has no field distinguishing UDM stock from iMMS on-hand (Round 4 R8).
