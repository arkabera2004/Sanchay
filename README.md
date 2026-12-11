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

### End-to-end smoke test

Requires both servers running (seeded + a weekly run already triggered) so the screens render real data:

```bash
cd frontend
PLAYWRIGHT_BASE_URL=http://localhost:3001 npm run test:e2e   # adjust port to match `next dev`'s actual port
```

Screenshots of all 10 screens at 1440x900 land in `docs/screenshots/`.

## API endpoints

| Method | Path | Purpose |
|---|---|---|
| GET | `/health` | Liveness check |
| GET | `/summary` | Cover Health % and healthy/warning/critical counts |
| GET | `/depots` | All depots |
| GET | `/items?search=&criticality=` | Searchable item catalog |
| GET | `/items/{pl}/depots/{depot_code}` | Full item card: forecast, policy, cover, pending proposals, sources |
| GET | `/exceptions?status=&priority=` | Exception queue |
| GET | `/forecasts?confidence=` | Forecast list across the catalog |
| GET | `/policies` | Policy list across the catalog (today-vs-proposed AAC) |
| GET | `/proposals` | All proposals |
| POST | `/proposals/{id}/decision` | `{"decision": "approve"\|"change"\|"reject", "note"?}` — writes `audit_log` |
| GET | `/runs` | Recent orchestrator runs |
| GET | `/runs/{run_id}` | Node-level detail for one run (the Agent runs graph) |
| POST | `/runs/weekly` / `/runs/daily` | Trigger a run |
| POST | `/bodham/ask` | `{"question": "..."}` → answer + linked record refs |

## Docs

- `docs/PLAN.md` — phase checklist
- `docs/PROGRESS.md` — running log, resume point if interrupted
- `docs/DECISIONS.md` — decisions, derivations, and workarounds
- `docs/DESIGN-REFERENCE.md` — Vakyam visual reference notes
- `docs/ARCHITECTURE.md` — system architecture
- `docs/screenshots/` — Playwright smoke-test screenshots of every screen
