#!/usr/bin/env bash
# Resets Sanchay to a clean, repeatable demo state on port 8020:
# fresh seed-73 data, a cold var/ (no DB), a full weekly run (every
# pair, no pairs_limit), the analytics rollup, then a set of checks
# that fail loudly if the demo state isn't what the walkthrough
# expects. Never pass --pairs-limit here - a capped run is why the
# live 8020 data was wrong before this script existed.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

PORT=8020
BASE="http://127.0.0.1:${PORT}"
VENV_PY="$ROOT/.venv/bin/python"
RUN_TIMEOUT_SECONDS=1800   # 30 minutes
POLL_SECONDS=60

log() { printf '[demo_reset] %s\n' "$1"; }

FAIL=0

log "stopping anything on :${PORT}"
if lsof -tiTCP:"${PORT}" -sTCP:LISTEN >/dev/null 2>&1; then
  kill "$(lsof -tiTCP:"${PORT}" -sTCP:LISTEN)" 2>/dev/null || true
  sleep 1
fi

log "wiping var/ (DB + generated state)"
rm -rf "$ROOT/var"

log "regenerating the seed-73 dataset (data/sanchay/generate.py) - fails loudly on any self-check FAIL"
PYTHONPATH="accelerators/sanchay:." "$VENV_PY" data/sanchay/generate.py

log "check: regenerating left the tracked generated files (policy.json, as_of.json) byte-identical to what's committed"
GEN_DIFF=$(git -C "$ROOT" status --porcelain -- data/sanchay/policy.json data/sanchay/as_of.json)
if [ -n "$GEN_DIFF" ]; then
  log "FAIL: generate.py produced a different policy.json/as_of.json than what's committed - git status:"
  echo "$GEN_DIFF"
  FAIL=1
else
  log "ok: policy.json/as_of.json match the committed version"
fi

log "starting the backend on :${PORT}"
mkdir -p "$ROOT/var"
PYTHONPATH="accelerators/sanchay:." nohup "$ROOT/.venv/bin/uvicorn" api.main:app --port "${PORT}" \
  > "$ROOT/var/uvicorn.log" 2>&1 &
UVICORN_PID=$!
for _ in $(seq 1 30); do
  if curl -s -o /dev/null "${BASE}/sanchay/health" 2>/dev/null || curl -s -o /dev/null "${BASE}/docs" 2>/dev/null; then
    break
  fi
  sleep 1
done

log "starting one full weekly run (no pairs_limit) - timeout ${RUN_TIMEOUT_SECONDS}s, progress every ${POLL_SECONDS}s"
START_TS=$(date +%s)
curl -s -X POST "${BASE}/sanchay/runs" \
  -H "Content-Type: application/json" -H "X-Role: admin" \
  -d '{"workspace": "default", "params": {}}' \
  > "$ROOT/var/run-result.json" &
CURL_PID=$!

ELAPSED=0
while kill -0 "$CURL_PID" 2>/dev/null; do
  sleep "$POLL_SECONDS"
  ELAPSED=$(( $(date +%s) - START_TS ))
  STEPS=$(curl -s "${BASE}/runs?limit=1" -H "X-Role: admin" 2>/dev/null | "$VENV_PY" -c "
import json, sys
try:
    runs = json.load(sys.stdin)
    print(runs[0]['id'][:8] if runs else '?')
except Exception:
    print('?')
" 2>/dev/null || echo "?")
  log "weekly run still in progress - ${ELAPSED}s elapsed (run ${STEPS})"
  if [ "$ELAPSED" -ge "$RUN_TIMEOUT_SECONDS" ]; then
    log "FAIL: weekly run exceeded ${RUN_TIMEOUT_SECONDS}s - killing uvicorn and aborting"
    kill "$UVICORN_PID" 2>/dev/null || true
    exit 1
  fi
done
wait "$CURL_PID" || true
RUN_TIME=$(( $(date +%s) - START_TS ))

RUN_STATUS=$("$VENV_PY" -c "import json; print(json.load(open('$ROOT/var/run-result.json'))['status'])" 2>/dev/null || echo "unknown")
if [ "$RUN_STATUS" != "done" ] && [ "$RUN_STATUS" != "paused" ]; then
  log "FAIL: weekly run ended with status '${RUN_STATUS}', expected done or paused"
  cat "$ROOT/var/run-result.json"
  exit 1
fi
log "weekly run finished: status=${RUN_STATUS}, ${RUN_TIME}s"

log "refreshing analytics"
curl -sf -X POST "${BASE}/sanchay/analytics/refresh" -H "X-Role: stores_officer" > /dev/null

log "check: GET /sanchay/home items_checked == 2840"
ITEMS_CHECKED=$(curl -s "${BASE}/sanchay/home" -H "X-Role: admin" | "$VENV_PY" -c "import json,sys; print(json.load(sys.stdin)['items_checked'])")
if [ "$ITEMS_CHECKED" != "2840" ]; then
  log "FAIL: items_checked=${ITEMS_CHECKED}, expected 2840"
  FAIL=1
else
  log "ok: items_checked=2840"
fi

log "check: hero proposal (PL 3010 2217, WD-A) exists and is pending"
HERO_STATUS=$("$VENV_PY" -c "
import sqlite3
conn = sqlite3.connect('$ROOT/var/sanchay.db')
conn.row_factory = sqlite3.Row
row = conn.execute(\"SELECT status FROM sanchay_proposal WHERE pl_number = '3010 2217' AND depot_code = 'WD-A' ORDER BY id DESC LIMIT 1\").fetchone()
print(row['status'] if row else 'MISSING')
")
if [ "$HERO_STATUS" != "pending" ]; then
  log "FAIL: hero proposal status is '${HERO_STATUS}', expected pending"
  FAIL=1
else
  log "ok: hero proposal is pending"
fi

log "check: every analytics endpoint returns 200 with non-empty tables"
for page in inventory abc-ved consumption vendors orders impact; do
  CODE=$(curl -s -o "$ROOT/var/analytics-${page}.json" -w '%{http_code}' "${BASE}/sanchay/analytics/${page}" -H "X-Role: admin")
  if [ "$CODE" != "200" ]; then
    log "FAIL: /sanchay/analytics/${page} returned ${CODE}"
    FAIL=1
    continue
  fi
  # Any non-empty list anywhere in the response counts as a populated
  # table - not just ones nested under a `rows` key (impact's by_week/
  # reject_reasons/accuracy_by_pattern are bare top-level lists, and
  # right after a reset with zero officer decisions made yet,
  # by_week/reject_reasons/by_depot are legitimately empty while
  # accuracy_by_pattern - built from backtest data, not decisions -
  # still has real rows).
  NONEMPTY=$("$VENV_PY" -c "
import json
body = json.load(open('$ROOT/var/analytics-${page}.json'))
def has_rows(obj):
    if isinstance(obj, dict):
        return any(has_rows(v) for v in obj.values())
    if isinstance(obj, list):
        return len(obj) > 0 or any(has_rows(v) for v in obj)
    return False
print('yes' if has_rows(body) else 'no')
")
  if [ "$NONEMPTY" != "yes" ]; then
    log "FAIL: /sanchay/analytics/${page} has no non-empty table"
    FAIL=1
  else
    log "ok: /sanchay/analytics/${page}"
  fi
  rm -f "$ROOT/var/analytics-${page}.json"
done

log "check: GET /audit/verify returns ok"
AUDIT_OK=$(curl -s "${BASE}/audit/verify" -H "X-Role: admin" | "$VENV_PY" -c "import json,sys; print(json.load(sys.stdin).get('ok'))")
if [ "$AUDIT_OK" != "True" ]; then
  log "FAIL: /audit/verify ok=${AUDIT_OK}"
  FAIL=1
else
  log "ok: /audit/verify ok=True"
fi

rm -f "$ROOT/var/run-result.json"

log "stopping the backend (demo_start.sh brings it back up cleanly)"
kill "$UVICORN_PID" 2>/dev/null || true
wait "$UVICORN_PID" 2>/dev/null || true

if [ "$FAIL" -ne 0 ]; then
  log "DEMO RESET FAILED - see FAIL lines above"
  exit 1
fi

log "DEMO RESET OK - weekly run took ${RUN_TIME}s"
