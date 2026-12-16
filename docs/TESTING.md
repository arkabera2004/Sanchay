# Testing

## Automated

```bash
# Backend
cd backend && source .venv/bin/activate
ruff check .
pytest -q                 # 85 tests, includes test_golden_brake_block.py

# Frontend
cd frontend
npm run lint
npx tsc --noEmit
npm run build

# End-to-end (both servers running, seeded + a weekly run already triggered)
cd frontend
PLAYWRIGHT_BASE_URL=http://localhost:3001 npm run test:e2e
```

The e2e suite is four files under `frontend/e2e/`:

| File | What it checks |
|---|---|
| `smoke.spec.ts` | Every one of the 10 screens loads, shows real (non-empty) data, has zero console errors. Screenshots to `docs/screenshots/`. |
| `mobile-screenshots.spec.ts` | Same 10 screens at 375px, to `docs/screenshots/mobile/`. |
| `flows.spec.ts` | 8 user journeys: approve/change/reject a proposal, move an exception through a status transition, trigger a weekly run, ask Bodham and navigate via a record chip, download the proposals CSV, confirm the draft-demand button is disabled when `DEMAND_PROPOSAL_WRITE_ENABLED=false`. |
| `a11y.spec.ts` | axe-core against all 10 screens. Fails the gate only on `serious`/`critical` violations; `moderate`/`minor` are logged to the console, not failed — a few are expected on a dark, data-dense dashboard. |

## Manual test checklist

Run through this after `./scripts/dev.sh` is up (backend `:8010`, frontend `:3001`), with the Chrome tab open on the Dashboard.

### Dashboard
- [ ] Cover Health ring/number renders, Healthy/Warning/Critical counts sum to the total
- [ ] DepotMap dots are colored by worst-exception status, hover shows a tooltip, click filters the Exception Queue below
- [ ] Item panel on the right shows the golden example (PL-00231 @ Wagon Depot 1): 38 days cover, 900-unit transfer, ~4,100-unit demand proposal
- [ ] Approve/Change/Reject on the Item panel's proposal updates its status without a page reload

### Items
- [ ] Search by PL number and by description both filter the table
- [ ] Clicking a PL number column header toggles ascending/descending sort
- [ ] Clicking a row navigates to that item's detail page

### Item detail
- [ ] Depot switcher (when the item stocks more than one depot) jumps to the other depot's page
- [ ] Demand card shows a p10-p90 band with a p50 marker
- [ ] "View sources" opens a drawer with 4 tabs (Issues/Stock/PO/Lead time), each showing real seeded rows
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

### Settings
- [ ] Service levels by criticality, review period, default lot size, both feature flags (with status badges), and last weekly/daily run timestamps all render real values from `GET /settings`

### Acting officer
- [ ] The "Acting as" selector in the top bar lists the real officer roster and persists the choice across page navigation (not across a hard refresh, by design — it's `localStorage`)

### Cross-cutting
- [ ] No raw hex/`gray-`/`white/`/`text-[`/direct Font Awesome import appears outside `AppIcon` (`grep` audit — see the final-gate step in `docs/PROGRESS.md`)
- [ ] Every screen keeps its "Illustrative data" badge and reads real data from the backend, not hardcoded values
- [ ] Resize to 375/768/1024/1440/1920px: no clipped text, no horizontal scroll on the page itself (tables may scroll internally), no overlapping elements
