# Stage 1 — Scaffold

## What was built

- `accelerators/sanchay/` — `wayam_sanchay` package (pyproject.toml, 8 empty
  modules: `analysis`, `models`, `policy`, `planner`, `workflow`, `store`,
  `ask`, `api`). `api.py` already carries the empty `APIRouter(prefix="/sanchay")`.
- `api/main.py` — the root FastAPI app, mounts `core`'s and `wayam_sanchay`'s
  routers. `GET /health` lists `["sanchay"]`.
- `data/sanchay/`, `tests/sanchay/`, `tests/golden/sanchay/` scaffolded.
- `requirements.txt` — `fastapi, uvicorn, pytest, ruff, httpx, lightgbm, shap`
  (the only two new dependencies Section 0.5 allows).
- `core/` — the thin shim standing in for the real `wayam_core` (not found on
  this machine, see DECISIONS.md): sqlite-backed `runs`/`node_runs`/
  `step_outputs`/`audit_log`/`inbox` tables, `@step`, `Workflow` (pause on
  `needs_you`, resume/retry-from-step without rerunning done steps),
  `Ctx.log/needs_you/audit/llm`, a sha256 hash-chained audit log, and
  `GET /runs`, `/runs/{id}`, `/audit`, `/audit/verify`. Documented fully in
  `docs/sanchay/CORE_SHIM.md`.

## Proof numbers

- `ruff check .` → All checks passed
- `pytest tests/sanchay -q` → **8 passed** (health + 7 core-shim tests,
  including pause/resume-without-rerun/failed-step/hash-tamper-detection/
  llm-fallback)
- Live-verified with `uvicorn api.main:app --port 8020` (port 8000 is held by
  an unrelated project on this machine, see DECISIONS.md):
  - `GET /health` → `{"status":"ok","modules":["sanchay"]}`
  - `GET /runs` → `[]`
  - `GET /audit/verify` → `{"ok":true,"broken_at":null,"entries":0}`

## Commits

9 commits on `sanchay/stage-01` (branched from `sanchay/integration`):
scaffold, router mount, test/data dirs, requirements.txt, health test,
core storage+audit, core workflow engine, core API+docs, this stage's
PLAN/DECISIONS updates.

## Still open

- `core/` is a shim, not the real `wayam_core` — swap it if/when the real
  Wayam Accelerators Backend repo is found (CORE_SHIM.md lists every symbol
  to match).
- No `/runs` trigger endpoint yet (`POST /sanchay/runs` is Stage 6, S6.01) —
  Stage 1's `Workflow` is exercised only by its own tests so far.
