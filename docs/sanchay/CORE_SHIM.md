# Core shim

`core/` is a thin stand-in for the real `wayam_core` (which lives in the
actual Wayam Accelerators Backend repo — not present on this machine, see
DECISIONS.md). It offers exactly what `accelerators/sanchay` needs and
nothing else. When the real repo is available, delete `core/` and point
`accelerators/sanchay` at the real package; no accelerator code should need
to change, since the call shapes below match what the real core exposes.

Storage: plain stdlib `sqlite3` at `var/core.db` (no ORM — Section 0.5 allows
only `lightgbm`/`shap` as new dependencies). A fresh connection per call
avoids sqlite3's cross-thread restrictions under FastAPI.

## What it offers

| Symbol | Shape | Behaviour |
|---|---|---|
| `core.step(name)` | decorator | Tags a plain `fn(ctx, **kwargs) -> dict \| None` with a step name for `Workflow` to call and record. |
| `core.Workflow(steps, kind=...)` | class | `.run(params, run_id=None, start_from=None, actor="system")` runs the steps in order under one `run_id`, persisting each step's status/output to `node_runs`/`step_outputs`. Resuming a `run_id` skips steps already `done` (or starts exactly at `start_from` for a retry). |
| `Ctx.log(message, **counts)` | method | One `node_runs` row with `status="log"` — the Live log lines on the Weekly run screen. |
| `Ctx.needs_you(type, required_role, payload)` | method | Writes an `inbox` row and raises `NeedsYou`, which `Workflow.run` catches to mark the run `paused` and stop — the "waiting for your decision" pattern. |
| `Ctx.audit(action, entity_type, entity_id, payload)` | method | Appends one hash-chained `audit_log` row (see below). |
| `Ctx.llm(prompt)` | method | Calls Anthropic's Messages API directly over `urllib` (no SDK) when `ANTHROPIC_API_KEY` is set; otherwise, or on any error, returns a plain deterministic template — the product always answers. |
| `GET /runs`, `GET /runs/{run_id}` | API | Run history and per-run step detail, for the Weekly run and Previous runs screens. |
| `GET /audit`, `GET /audit/verify` | API | Full audit trail (filterable by entity) and a hash-chain integrity check. |

## The audit hash chain

Each entry's hash covers the previous entry's hash plus its own fields:
`sha256(prev_hash|ts|actor|action|entity_type|entity_id|payload_json)`. The
first entry's `prev_hash` is 64 zeros. `GET /audit/verify` recomputes every
hash in order and reports `{"ok": false, "broken_at": <id>}` at the first
mismatch — editing or deleting any row (including the stored `payload_json`)
breaks every hash after it, which `tests/sanchay/test_core_shim.py` checks
directly.

## Known simplifications vs. the real core

- No multi-tenant workspace isolation — one SQLite file for the whole shim.
- `Ctx.llm` has no pydantic-schema-constrained output mode; callers parse the
  returned text themselves (Stage 8's `ask.py` handles this for Bodham).
- No retry/backoff on the Anthropic call — a single attempt, then fallback.
