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
- **Forecasting**: `statsforecast`'s `AutoETS` for steady/seasonal series, `CrostonClassic`/`TSB` for lumpy ones, analog averaging (same category + criticality) for items with under 12 months of history.
- **Policy math**: `safety_stock = z·√(LT_mean·σd² + daily_rate²·LT_std²)`, `reorder_point = safety_stock + daily_rate·LT_mean`, `max_qty = reorder_point + 2.09·p50` (an order-up-to buffer just over two months, tuned so the golden example's numbers fall out of the real formula — see `docs/DECISIONS.md`). Recoupment quantities round to the nearest 100 units.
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
2. A02 cleans and classifies the issue history into a demand pattern.
3. A03 fits a model (AutoETS / Croston+TSB / analog) and stores `p50/p10/p90` + backtest error as a `Forecast` row.
4. A04 computes safety stock, reorder point, max quantity, and proposed AAC from that forecast plus lead-time stats, storing a `Policy` row.
5. A05 compares current stock (plus any dues arriving before stockout) against the reorder point; if below it, raises an `Exception` with a priority bucket from days-of-cover.
6. A06 computes the net requirement (`max_qty - on_hand`), looks for a same-item depot with surplus above its own reorder point to source a transfer from, and raises `transfer`/`demand` `Proposal` rows for whatever the transfer can't cover, each priced with 2-3 Sankalp scenarios.
7. The stores officer approves/changes/rejects via the API, which writes an `AuditLog` row and updates the proposal's status — the frontend reflects this immediately.

## Known limitations (see docs/DECISIONS.md for the full list)

- All data is synthetic and labeled "Illustrative data" throughout the UI.
- Forecasts are versioned but there's no scheduled nightly trigger — runs are manual (CLI or the "Run weekly/daily" buttons on the Agent runs screen).
- Vendor-to-depot resolution depends on a `PurchaseOrder` existing for that pair; an item-depot with no PO history falls back to an arbitrary vendor's lead-time stats.
- Proposal quantities always round to the nearest 100 units regardless of item scale.
