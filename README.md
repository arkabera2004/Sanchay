# Sanchay

Demand-and-inventory intelligence system in the CRIS Procurement Intelligence suite (Indian Railways stores). Reads what iMMS, UDM and IREPS already record, forecasts issues for every item at every depot, sets stock policy, and gives the stores officer a recoupment proposal before cover runs out. **Read-only in phase 1** — nothing is ordered or moved without the stores officer. All data is synthetic and labeled "Illustrative data".

## Stack

- `frontend/` — Next.js (App Router) + TypeScript + Tailwind CSS v3 + Font Awesome
- `backend/` — Python 3.12 + FastAPI + SQLAlchemy + pandas + statsforecast

## Run locally

### Backend

```bash
cd backend
python3.12 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
python -m sanchay seed
python -m sanchay run --weekly
uvicorn sanchay.api.main:app --reload
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

## Docs

- `docs/PLAN.md` — phase checklist
- `docs/PROGRESS.md` — running log, resume point if interrupted
- `docs/DECISIONS.md` — decisions and workarounds
- `docs/DESIGN-REFERENCE.md` — Vakyam visual reference notes
- `docs/ARCHITECTURE.md` — system architecture (added in Phase 10)
