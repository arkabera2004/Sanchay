# Testing

## Automated

```bash
# Backend
cd backend && source .venv/bin/activate
ruff check .
pytest -q                 # 131 tests, includes test_golden_brake_block.py — ~5.5-6.5 min
                           # (real rolling-origin backtesting across ~250 series x up to 5 models, Round 4 R6)
rm -f .test-sanchay.db     # between separate pytest invocations — a pre-existing flakiness, not
                           # specific to this change, if you re-run without deleting the stale DB file first

# Frontend
cd frontend
npm run lint
npx tsc --noEmit
npm run build

# End-to-end (both servers running, seeded + a weekly run already triggered)
cd frontend
PLAYWRIGHT_BASE_URL=http://localhost:3001 npm run test:e2e   # 46 tests, workers: 1 (shared live backend)
```

The e2e suite is four files under `frontend/e2e/`:

| File | What it checks |
|---|---|
| `smoke.spec.ts` | Every one of the 12 screens loads, shows real (non-empty) data, has zero console errors. Screenshots to `docs/screenshots/`. |
| `mobile-screenshots.spec.ts` | Same 10 core screens at 375px, to `docs/screenshots/mobile/`. |
| `flows.spec.ts` | 12 user journeys: approve/change/reject a proposal, move an exception through a status transition, trigger a daily run (not weekly — see note below), ask Bodham and navigate via a record chip, download the proposals CSV, confirm the draft-demand button is disabled when `DEMAND_PROPOSAL_WRITE_ENABLED=false`, rule book page renders a status badge, a rule-basis chip opens its Drawer, the data-mode banner shows a tooltip, the item detail 12-month forecast chart shows a model-comparison table with a winner. |
| `a11y.spec.ts` | axe-core against all 12 screens. Fails the gate only on `serious`/`critical` violations; `moderate`/`minor` are logged to the console, not failed — a few are expected on a dark, data-dense dashboard. |

**Round 4 note — weekly vs. daily run in e2e tests**: R6 made the weekly run's real rolling-origin backtest take minutes, not seconds, and the dev backend is a single-worker `uvicorn --reload` process — one in-flight weekly-run request blocks every other request (including other tests) sharing that backend. `flows.spec.ts` triggers "Run daily" instead (A05-A06 only, reuses existing forecasts, stays fast) to actually test a full day's run-and-appear-in-list cycle without stalling the suite. If you need to exercise "Run weekly" from the UI, expect it to take several minutes and don't run other e2e tests at the same time.

## Manual test checklist

Run through this after `./scripts/dev.sh` is up (backend `:8010`, frontend `:3001`), with the Chrome tab open on the Dashboard.

### Dashboard
- [ ] Cover Health ring/number renders, Healthy/Warning/Critical counts sum to the total
- [ ] DepotMap dots are colored by worst-exception status, hover shows a tooltip, click filters the Exception Queue below
- [ ] Item panel on the right shows the golden example (PL-00231 @ Wagon Depot 1) — numbers have shifted across Round 4's real-logic changes (see `docs/DECISIONS.md` for the full derivation); roughly 37 days cover, ~600-unit transfer, ~19,600-unit demand proposal
- [ ] Approve/Change/Reject on the Item panel's proposal updates its status without a page reload
- [ ] Data-mode banner (top right, replacing the old static "Illustrative data" badge) reads "Synthetic demo" and shows its tooltip on hover

### Items
- [ ] Search by PL number and by description both filter the table
- [ ] Clicking a PL number column header toggles ascending/descending sort
- [ ] Clicking a row navigates to that item's detail page

### Item detail
- [ ] Depot switcher (when the item stocks more than one depot) jumps to the other depot's page
- [ ] Demand card shows a p10-p90 band with a p50 marker
- [ ] "12-month forecast" card shows a 12-bar chart (p10-p90 band + p50 marker per month) and a model-comparison table with a "Winner" badge on the actual winning model
- [ ] "View sources" opens a drawer with 4 tabs (Issues/Stock/PO/Lead time), each showing real seeded rows
- [ ] AAC panel and each proposal card has a "Rule basis" chip — clicking opens a Drawer listing the matched rule book entries (description, status badge, source link)
- [ ] A demand proposal card shows the NPQ line-item breakdown (lead time, coverage period, daily rate, requirement, safety stock, on hand, dues, cap ceiling, final NPQ) — not shown on transfer proposals
- [ ] Approve/Change/Reject on a proposal card works and disables after deciding

### Exceptions
- [ ] All 7 filter chips (All/Critical/Warning/Info/Open/In progress/Today) show correct live counts
- [ ] Search box filters by PL number or description
- [ ] Status dropdown per row only offers forward-allowed transitions (open → in_progress/resolved; in_progress → resolved; resolved has no further moves)
- [ ] Assignee field commits on blur
- [ ] Checking rows shows a bulk-action bar; "Mark in progress"/"Mark resolved" updates all eligible selected rows
- [ ] "Export CSV" downloads `exceptions.csv`

### Forecasts
- [ ] Confidence and model filter chips narrow the table
- [ ] "Overall forecast accuracy" line renders a number
- [ ] WAPE and Bias columns are populated for every row

### Policy
- [ ] Delta column shows a signed % with a colored up/down arrow, "—" when there's no AAC on record
- [ ] Sorting works on at least one numeric column
- [ ] Each row's "Rule basis" chip opens a Drawer with that row's actual rule_ids (e.g. a vital-criticality item shows `service_level_vital`)

### Proposals
- [ ] Consecutive proposals for the same item/depot are grouped under one item cell
- [ ] "Details" opens a drawer with reasons/sources/scenarios; an approved demand proposal shows a "Draft demand CSV" button (disabled unless `DEMAND_PROPOSAL_WRITE_ENABLED=true`)
- [ ] "Change" opens a drawer with qty/land-by inputs; saving updates the row's qty/land-by and status
- [ ] "Export CSV" downloads `proposals.csv`

### Agent runs
- [ ] "Run weekly"/"Run daily" trigger a run and it appears in "Recent runs" with status + duration
- [ ] Node graph shows all 6 agent lanes with labeled connectors between them, and a two-pronged branch connector after Agent 06 (Transfer proposals / Demand proposals)
- [ ] A failed node (if one exists) gets error-colored styling and shows its notes

### Ask Bodham
- [ ] A suggested-question chip submits and returns an answer
- [ ] Record-ref chips are real links; clicking one navigates to the right item's detail page
- [ ] A nonsense PL number gets a graceful "couldn't match" answer, not an error

### Rule book
- [ ] Every rule book entry (19 rows) renders with a status badge (Official green/Assumed amber/To verify grey) matching its actual `GET /rules` status
- [ ] A rule with a source URL opens it in a new tab with `rel="noopener"`; a rule with no URL shows "—"

### Benchmark
- [ ] "Series scored" shows a real number (2,674 after a full `python -m sanchay benchmark carparts` run)
- [ ] Mean MASE table is sorted lowest-first; win counts table is sorted highest-first
- [ ] If no benchmark run has ever happened, shows an EmptyState instead of an error

### Settings
- [ ] Service levels by criticality, review period, default lot size, both feature flags (with status badges), and last weekly/daily run timestamps all render real values from `GET /settings`
- [ ] Service levels and review period each show an "Assumed" `AssumptionBadge` (matching their actual rule book status); default lot size shows none (not rule-sourced)
- [ ] "Data import" card shows the current `DATA_MODE`, last import time, and a rows-ok/rows-rejected table per CSV table from `GET /data-status` (empty/placeholder until a CSV import has ever run)
- [ ] "by Wayam AI" byline at the bottom, next to the small Wayam mark

### Acting officer
- [ ] The "Acting as" selector in the top bar lists the real officer roster and persists the choice across page navigation (not across a hard refresh, by design — it's `localStorage`)

### Cross-cutting
- [ ] No raw hex/`gray-`/`white/`/`text-[`/direct Font Awesome import appears outside `AppIcon` (`grep` audit — see the final-gate step in `docs/PROGRESS.md`)
- [ ] Every screen keeps its "Illustrative data" badge and reads real data from the backend, not hardcoded values
- [ ] Resize to 375/768/1024/1440/1920px: no clipped text, no horizontal scroll on the page itself (tables may scroll internally), no overlapping elements
