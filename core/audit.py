"""Hash-chained audit log — each entry's hash covers the previous entry's
hash plus its own fields, so any edit or deletion breaks the chain from that
point on. /audit/verify recomputes the chain and reports the first break."""

import datetime as dt
import hashlib
import json

from core.db import get_connection

GENESIS_HASH = "0" * 64


def _entry_hash(prev_hash: str, ts: str, actor: str, action: str, entity_type: str, entity_id: str, payload_json: str) -> str:
    material = f"{prev_hash}|{ts}|{actor}|{action}|{entity_type}|{entity_id}|{payload_json}"
    return hashlib.sha256(material.encode()).hexdigest()


def write_audit(actor: str, action: str, entity_type: str, entity_id: str, payload: dict | None = None) -> dict:
    conn = get_connection()
    try:
        row = conn.execute("SELECT hash FROM audit_log ORDER BY id DESC LIMIT 1").fetchone()
        prev_hash = row["hash"] if row else GENESIS_HASH
        ts = dt.datetime.now(dt.UTC).isoformat()
        payload_json = json.dumps(payload or {}, sort_keys=True)
        entry_hash = _entry_hash(prev_hash, ts, actor, action, entity_type, entity_id, payload_json)
        conn.execute(
            "INSERT INTO audit_log (ts, actor, action, entity_type, entity_id, payload_json, prev_hash, hash) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (ts, actor, action, entity_type, entity_id, payload_json, prev_hash, entry_hash),
        )
        conn.commit()
        return {
            "ts": ts, "actor": actor, "action": action, "entity_type": entity_type,
            "entity_id": entity_id, "payload": payload or {}, "prev_hash": prev_hash, "hash": entry_hash,
        }
    finally:
        conn.close()


def list_audit(entity_type: str | None = None, entity_id: str | None = None) -> list[dict]:
    conn = get_connection()
    try:
        query = "SELECT * FROM audit_log"
        params: list[str] = []
        clauses = []
        if entity_type:
            clauses.append("entity_type = ?")
            params.append(entity_type)
        if entity_id:
            clauses.append("entity_id = ?")
            params.append(entity_id)
        if clauses:
            query += " WHERE " + " AND ".join(clauses)
        query += " ORDER BY id ASC"
        rows = conn.execute(query, params).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def verify_chain() -> dict:
    """Recomputes every entry's hash from its own fields and the previous
    entry's stored hash. Returns {"ok": bool, "broken_at": id | None}."""
    conn = get_connection()
    try:
        rows = conn.execute("SELECT * FROM audit_log ORDER BY id ASC").fetchall()
    finally:
        conn.close()

    expected_prev = GENESIS_HASH
    for row in rows:
        if row["prev_hash"] != expected_prev:
            return {"ok": False, "broken_at": row["id"]}
        recomputed = _entry_hash(
            row["prev_hash"], row["ts"], row["actor"], row["action"],
            row["entity_type"], row["entity_id"], row["payload_json"],
        )
        if recomputed != row["hash"]:
            return {"ok": False, "broken_at": row["id"]}
        expected_prev = row["hash"]
    return {"ok": True, "broken_at": None, "entries": len(rows)}
