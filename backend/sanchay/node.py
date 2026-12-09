"""The @node decorator: wraps one pipeline step, logs it to node_runs.

Usage:

    @node("Agent 03", "Backtest")
    def backtest(...):
        ...
        record(rows_in=120, rows_out=120, notes="WAPE 0.18")
        return result
"""

from __future__ import annotations

import datetime as dt
import functools
from contextvars import ContextVar
from dataclasses import dataclass

from sanchay.db import get_session
from sanchay.models import AgentRun, NodeRun

current_run_id: ContextVar[str | None] = ContextVar("current_run_id", default=None)


def _utcnow() -> dt.datetime:
    return dt.datetime.now(dt.UTC)


@dataclass
class _NodeContext:
    rows_in: int = 0
    rows_out: int = 0
    notes: str = ""


current_node_ctx: ContextVar[_NodeContext | None] = ContextVar("current_node_ctx", default=None)


def record(rows_in: int | None = None, rows_out: int | None = None, notes: str | None = None) -> None:
    ctx = current_node_ctx.get()
    if ctx is None:
        return
    if rows_in is not None:
        ctx.rows_in = rows_in
    if rows_out is not None:
        ctx.rows_out = rows_out
    if notes is not None:
        ctx.notes = notes


def node(agent: str, name: str):
    def decorator(fn):
        @functools.wraps(fn)
        def wrapper(*args, **kwargs):
            run_id = current_run_id.get() or "manual"
            ctx = _NodeContext()
            token = current_node_ctx.set(ctx)
            session = get_session()
            node_run = NodeRun(run_id=run_id, agent=agent, node=name, status="running")
            session.add(node_run)
            session.commit()
            try:
                result = fn(*args, **kwargs)
                node_run.status = "success"
                return result
            except Exception as exc:
                node_run.status = "failed"
                ctx.notes = f"{ctx.notes} {exc}".strip()
                raise
            finally:
                node_run.ended_at = _utcnow()
                node_run.rows_in = ctx.rows_in
                node_run.rows_out = ctx.rows_out
                node_run.notes = ctx.notes
                session.commit()
                session.close()
                current_node_ctx.reset(token)

        return wrapper

    return decorator


class agent_run:
    """Context manager: one row in agent_runs for the duration of one agent's nodes."""

    def __init__(self, agent: str, trigger: str):
        self.agent = agent
        self.trigger = trigger
        self.session = get_session()
        self.record: AgentRun | None = None

    def __enter__(self) -> agent_run:
        self.record = AgentRun(
            run_id=current_run_id.get() or "manual",
            agent=self.agent,
            trigger=self.trigger,
            status="running",
        )
        self.session.add(self.record)
        self.session.commit()
        return self

    def __exit__(self, exc_type, exc, tb) -> bool:
        assert self.record is not None
        self.record.status = "failed" if exc_type else "success"
        self.record.ended_at = _utcnow()
        if exc:
            self.record.notes = str(exc)
        self.session.commit()
        self.session.close()
        return False
