# Sanchay

Demand-and-inventory intelligence system in the CRIS Procurement Intelligence suite (Indian Railways stores). Reads what iMMS, UDM and IREPS already record, forecasts issues for every item at every depot, sets stock policy, and gives the stores officer a recoupment proposal before cover runs out. **Read-only in phase 1** — nothing is ordered or moved without the stores officer. All data is synthetic and labeled "Illustrative data".

## Stack

- `frontend/` — Next.js (App Router) + TypeScript + Tailwind CSS v3 + Font Awesome
- `backend/` — Python 3.12 + FastAPI + SQLAlchemy + pandas + statsforecast

See `docs/ARCHITECTURE.md` for the full system design (6 agents, 40 nodes), and `docs/DECISIONS.md` for decisions, derivations, and known workarounds made along the way.

## Run locally

### Quick start

After the one-time setup below (backend venv + `pip install`, frontend `npm install`), start everything with:

```bash
./scripts/dev.sh
```

This seeds the DB on first run (if `backend/sanchay.db` doesn't exist yet), starts the backend on **:8010** and the frontend on **:3001**, and stops both on Ctrl-C. To wipe and reseed without restarting the servers: `./scripts/reset-data.sh`.

### One-time setup

```bash
cd backend
python3.12 -m venv .venv && source .venv/bin/activate   # Python 3.11+ required; avoid brand-new releases (wheel availability lags)
pip install -e ".[dev]"
cp .env.example .env

cd ../frontend
cp .env.local.example .env.local
npm install
```

### Running the pieces manually

```bash
cd backend && source .venv/bin/activate
python -m sanchay seed          # deterministic synthetic data, ~60 items x up to 8 depots x 36 months
python -m sanchay run --weekly  # runs all six agents, computes forecasts/policy/exceptions/proposals
python -m sanchay import --dir <folder>   # validate + load real CSVs (see docs/DATA_CONTRACT.md), writes import_report.json
python -m sanchay benchmark carparts      # downloads the Monash car-parts dataset, runs R6's model selection, writes docs/BENCHMARK.md
uvicorn sanchay.api.main:app --reload --port 8010

cd frontend
NEXT_PUBLIC_API_URL=http://localhost:8010 npx next dev -p 3001
```

Ports 8010/3001 are this project's dev defaults (8000/3000 are commonly occupied by other local services); adjust `NEXT_PUBLIC_API_URL` and `CORS_ORIGINS` together if you use different ports.

Environment variables (`backend/.env`, see `.env.example`):

| Variable | Default | Purpose |
|---|---|---|
| `DATABASE_URL` | `sqlite:///./sanchay.db` | Swap to Postgres with no code change |
| `ANTHROPIC_API_KEY` | unset | Enables a real Ask Bodham answer; app works fully without it (deterministic template fallback) |
| `CORS_ORIGINS` | `["http://localhost:3000", "http://localhost:3001"]` | Frontend origins allowed to call the API |
| `DEMAND_PROPOSAL_WRITE_ENABLED` | `false` | Phase 2 feature flag for iMMS draft-demand write-back; phase 1 is read-only |
| `SCHEDULER_ENABLED` | `false` | In-process asyncio scheduler — weekly Mon 06:00 IST, daily 06:00 IST, when on |
| `DATA_MODE` | `synthetic` | `synthetic` (demo seed) \| `benchmark` (car-parts dataset as the catalog) \| `cris` (real imported data) — reported by `GET /data-status` |

### Frontend

```bash
cd frontend
cp .env.local.example .env.local   # set NEXT_PUBLIC_API_URL to match the backend port above
npm install
npm run dev
```

### Tests

```bash
cd backend && ruff check . && pytest -q       # includes test_golden_brake_block.py
cd frontend && npm run lint && npx tsc --noEmit && npm run build
```

### End-to-end tests

Requires both servers running (seeded + a weekly run already triggered) so the screens render real data:

```bash
cd frontend
PLAYWRIGHT_BASE_URL=http://localhost:3001 npm run test:e2e   # adjust port to match `next dev`'s actual port
```

Runs all of `frontend/e2e/`: `smoke.spec.ts` (every screen loads, real data, no console errors — screenshots to `docs/screenshots/`), `mobile-screenshots.spec.ts` (same 10 screens at 375px, to `docs/screenshots/mobile/`), `flows.spec.ts` (approve/change/reject, exception status transition, run trigger, Bodham navigation, CSV download, draft-demand disabled), and `a11y.spec.ts` (axe-core, fails on serious/critical violations only). See `docs/TESTING.md` for a manual checklist covering what these don't.

## API endpoints

Full interactive docs at `/docs` (FastAPI's Swagger UI) once the backend is running.

| Method | Path | Purpose |
|---|---|---|
| GET | `/health` | Liveness check |
| GET | `/summary` | Cover Health % and healthy/warning/critical counts |
| GET | `/officers` | Fixed demo roster for the acting-officer selector |
| GET | `/settings` | Service levels, policy params, feature flags, last run times |
| GET | `/rules` | The rule book — every policy constant with its status (`official`/`assumed`/`to_verify`) and source |
| GET | `/depots` | All depots |
| GET | `/items?search=&criticality=` | Searchable item catalog |
| GET | `/items/{pl}/depots` | Depots stocking an item, worst cover first |
| GET | `/items/{pl}/depots/{depot_code}` | Full item card: forecast, policy, cover, pending proposals, sources |
| GET | `/items/{pl}/depots/{depot_code}/forecast` | 12-month forecast horizon (p10/p50/p90 per month) + every candidate model's score |
| GET | `/data-status` | Current `DATA_MODE` and the last CSV import's row counts/rejections |
| GET | `/sources?item=&kind=&depot=` | Raw seeded rows behind a number (`issues`\|`stock`\|`po`\|`lead_time`) |
| GET | `/exceptions?status=&priority=&search=&today=` | Exception queue |
| GET \| CSV | `/exceptions.csv` | Same query params, CSV export |
| PATCH | `/exceptions/{id}` | `{"status", "assignee"?}` — forward-only transitions, writes `audit_log` |
| GET | `/forecasts?confidence=` | Forecast list across the catalog |
| GET | `/outcomes` | Forecast vs actual — WAPE, bias%, overall accuracy |
| GET | `/policies` | Policy list across the catalog (today-vs-proposed AAC) |
| GET | `/proposals?include_superseded=` | All proposals |
| GET \| CSV | `/proposals.csv` | Same query params, CSV export |
| POST | `/proposals/{id}/decision` | `{"decision": "approve"\|"change"\|"reject", "note"?, "qty"?, "land_by"?}` — writes `audit_log` |
| GET | `/proposals/{id}/draft-demand` | CSV write-back draft, gated behind `DEMAND_PROPOSAL_WRITE_ENABLED` |
| GET | `/audit?entity_type=&entity_id=` | Newest-first trail of exception/proposal actions |
| GET | `/runs?limit=` | Recent orchestrator runs with status/duration |
| GET | `/runs/{run_id}` | Node-level detail for one run (the Agent runs graph) |
| POST | `/runs/weekly` / `/runs/daily` | Trigger a run |
| POST | `/bodham/ask` | `{"question": "..."}` → answer + linked record refs (each with a frontend `route`) |

All endpoints accept an optional `X-Officer` header (see `GET /officers` for valid values) — a demo-only acting identity, not real auth. Every 4xx/5xx response is shaped `{"detail": "..."}`.

## Docs

- `docs/PLAN.md` — phase checklist
- `docs/PROGRESS.md` — running log, resume point if interrupted
- `docs/DECISIONS.md` — decisions, derivations, and workarounds
- `docs/DESIGN-REFERENCE.md` — Vakyam visual reference notes
- `docs/DATA_CONTRACT.md` — CSV import schema (10 tables) for real iMMS/UDM data
- `docs/BENCHMARK.md` — model-selection results against the real Monash car-parts dataset
- `docs/ARCHITECTURE.md` — system architecture
- `docs/TESTING.md` — manual test checklist + what the automated suite covers
- `docs/screenshots/` — Playwright screenshots of every screen (desktop + `mobile/`)
