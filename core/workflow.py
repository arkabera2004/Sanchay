"""The @step decorator, Workflow runner, and per-run Ctx — see
docs/sanchay/CORE_SHIM.md. SQLite-backed (core/db.py) so runs, their step
history, the audit trail and paused proposals all survive a process
restart, matching what the real wayam_core offers.
"""

from __future__ import annotations

import datetime as dt
import json
import uuid
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

from core.audit import write_audit
from core.db import get_connection
from core.llm import call_llm


class NeedsYou(Exception):
    """Raised by Ctx.needs_you to pause a run at the current step."""

    def __init__(self, type: str, required_role: str, payload: dict):
        self.type = type
        self.required_role = required_role
        self.payload = payload
        super().__init__(f"needs_you: {type} ({required_role})")


@dataclass
class Ctx:
    run_id: str
    step_name: str
    actor: str = "system"

    def log(self, message: str, **counts: Any) -> None:
        conn = get_connection()
        try:
            conn.execute(
                "INSERT INTO node_runs (run_id, step, status, started_at, ended_at, counts_json, notes) "
                "VALUES (?, ?, 'log', ?, ?, ?, ?)",
                (self.run_id, self.step_name, dt.datetime.now(dt.UTC).isoformat(), None, json.dumps(counts), message),
            )
            conn.commit()
        finally:
            conn.close()

    def needs_you(self, type: str, required_role: str, payload: dict | None = None) -> None:
        conn = get_connection()
        try:
            conn.execute(
                "INSERT INTO inbox (run_id, type, required_role, payload_json, status, created_at) "
                "VALUES (?, ?, ?, ?, 'waiting', ?)",
                (self.run_id, type, required_role, json.dumps(payload or {}), dt.datetime.now(dt.UTC).isoformat()),
            )
            conn.commit()
        finally:
            conn.close()
        raise NeedsYou(type, required_role, payload or {})

    def audit(self, action: str, entity_type: str, entity_id: str, payload: dict | None = None) -> dict:
        return write_audit(self.actor, action, entity_type, entity_id, payload)

    def llm(self, prompt: str) -> str:
        text, used_llm = call_llm(prompt)
        self.log(f"llm call ({'real' if used_llm else 'template fallback'})")
        return text


def step(name: str) -> Callable:
    """Wraps a plain function so Workflow can call it as a named step and
    record one node_runs row per call, with its counts and any error."""

    def decorator(fn: Callable) -> Callable:
        fn._step_name = name
        return fn

    return decorator


@dataclass
class StepResult:
    name: str
    status: str
    output: dict = field(default_factory=dict)
    error: str | None = None


class Workflow:
    """Runs an ordered list of @step functions under one run_id, persisting
    status/outputs so a paused or failed run can be resumed or retried."""

    def __init__(self, steps: list[Callable], kind: str = "workflow"):
        self.steps = steps
        self.kind = kind

    def run(self, params: dict | None = None, run_id: str | None = None, start_from: str | None = None, actor: str = "system") -> dict:
        params = params or {}
        conn = get_connection()
        try:
            if run_id is None:
                run_id = str(uuid.uuid4())
                conn.execute(
                    "INSERT INTO runs (id, kind, status, started_at, params_json) VALUES (?, ?, 'running', ?, ?)",
                    (run_id, self.kind, dt.datetime.now(dt.UTC).isoformat(), json.dumps(params)),
                )
            else:
                conn.execute("UPDATE runs SET status = 'running' WHERE id = ?", (run_id,))
            conn.commit()

            done_steps = {
                row["step"] for row in conn.execute(
                    "SELECT DISTINCT step FROM node_runs WHERE run_id = ? AND status = 'done'", (run_id,)
                ).fetchall()
            }
            outputs: dict[str, dict] = {}
            for row in conn.execute("SELECT step, output_json FROM step_outputs WHERE run_id = ?", (run_id,)).fetchall():
                outputs[row["step"]] = json.loads(row["output_json"])
        finally:
            conn.close()

        started_from = start_from is None
        kwargs = dict(params)
        for prior in outputs.values():
            kwargs.update(prior)

        for fn in self.steps:
            name = getattr(fn, "_step_name", fn.__name__)
            if not started_from:
                if name == start_from:
                    started_from = True
                else:
                    continue
            elif name in done_steps and start_from is None:
                continue

            ctx = Ctx(run_id=run_id, step_name=name, actor=actor)
            conn = get_connection()
            started_at = dt.datetime.now(dt.UTC).isoformat()
            try:
                output = fn(ctx, **kwargs) or {}
                ended_at = dt.datetime.now(dt.UTC).isoformat()
                counts = {k: v for k, v in output.items() if isinstance(v, (int, float))}
                conn.execute(
                    "INSERT INTO node_runs (run_id, step, status, started_at, ended_at, counts_json, notes) "
                    "VALUES (?, ?, 'done', ?, ?, ?, '')",
                    (run_id, name, started_at, ended_at, json.dumps(counts)),
                )
                conn.execute(
                    "INSERT INTO step_outputs (run_id, step, output_json) VALUES (?, ?, ?) "
                    "ON CONFLICT(run_id, step) DO UPDATE SET output_json = excluded.output_json",
                    (run_id, name, json.dumps(output, default=str)),
                )
                conn.commit()
                kwargs.update(output)
            except NeedsYou:
                conn.execute("UPDATE runs SET status = 'paused' WHERE id = ?", (run_id,))
                conn.commit()
                conn.close()
                return {"run_id": run_id, "status": "paused", "step": name}
            except Exception as exc:  # noqa: BLE001 — recorded, not swallowed
                conn.execute(
                    "INSERT INTO node_runs (run_id, step, status, started_at, ended_at, counts_json, notes) "
                    "VALUES (?, ?, 'failed', ?, ?, '{}', ?)",
                    (run_id, name, started_at, dt.datetime.now(dt.UTC).isoformat(), str(exc)),
                )
                conn.execute("UPDATE runs SET status = 'failed', ended_at = ? WHERE id = ?", (dt.datetime.now(dt.UTC).isoformat(), run_id))
                conn.commit()
                conn.close()
                return {"run_id": run_id, "status": "failed", "step": name, "error": str(exc)}
            finally:
                conn.close()

        conn = get_connection()
        try:
            conn.execute("UPDATE runs SET status = 'done', ended_at = ? WHERE id = ?", (dt.datetime.now(dt.UTC).isoformat(), run_id))
            conn.commit()
        finally:
            conn.close()
        return {"run_id": run_id, "status": "done"}
