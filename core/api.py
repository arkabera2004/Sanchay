"""Core shim endpoints: run history, audit trail, and the hash-chain check."""

import json

from fastapi import APIRouter

from core.audit import list_audit, verify_chain
from core.db import get_connection

router = APIRouter()


@router.get("/runs")
def list_runs(limit: int = 20) -> list[dict]:
    conn = get_connection()
    try:
        rows = conn.execute("SELECT * FROM runs ORDER BY started_at DESC LIMIT ?", (limit,)).fetchall()
        return [dict(r) | {"params": json.loads(r["params_json"])} for r in rows]
    finally:
        conn.close()


@router.get("/runs/{run_id}")
def run_detail(run_id: str) -> dict:
    conn = get_connection()
    try:
        run = conn.execute("SELECT * FROM runs WHERE id = ?", (run_id,)).fetchone()
        steps = conn.execute("SELECT * FROM node_runs WHERE run_id = ? ORDER BY id ASC", (run_id,)).fetchall()
        return {
            "run": dict(run) if run else None,
            "steps": [dict(s) | {"counts": json.loads(s["counts_json"])} for s in steps],
        }
    finally:
        conn.close()


@router.get("/audit")
def audit_trail(entity_type: str | None = None, entity_id: str | None = None) -> list[dict]:
    return list_audit(entity_type, entity_id)


@router.get("/audit/verify")
def audit_verify() -> dict:
    return verify_chain()
