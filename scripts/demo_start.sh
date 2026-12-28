#!/usr/bin/env bash
# Starts the demo: backend on 8020, frontend production build on 3020,
# then pre-warms every page with one GET each so the first click in
# front of the client is fast. Does NOT reset data - run
# scripts/demo_reset.sh first for a clean state.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

API_PORT=8020
WEB_PORT=3020
API_BASE="http://127.0.0.1:${API_PORT}"
WEB_BASE="http://127.0.0.1:${WEB_PORT}"
VENV_PY="$ROOT/.venv/bin/python"

log() { printf '[demo_start] %s\n' "$1"; }

mkdir -p "$ROOT/var"

log "checking web/.env.local points at :${API_PORT}"
if ! grep -q "NEXT_PUBLIC_SANCHAY_API_BASE=http://127.0.0.1:${API_PORT}" "$ROOT/web/.env.local" 2>/dev/null; then
  log "FAIL: web/.env.local is missing or doesn't point at ${API_BASE} - fix it before building"
  exit 1
fi

if lsof -tiTCP:"${API_PORT}" -sTCP:LISTEN >/dev/null 2>&1; then
  log "backend already listening on :${API_PORT}, leaving it"
else
  log "starting the backend on :${API_PORT}"
  PYTHONPATH="accelerators/sanchay:." nohup "$ROOT/.venv/bin/uvicorn" api.main:app --port "${API_PORT}" \
    > "$ROOT/var/uvicorn.log" 2>&1 &
  disown
fi

log "waiting for backend health"
for _ in $(seq 1 30); do
  curl -s -o /dev/null "${API_BASE}/docs" 2>/dev/null && break
  sleep 1
done

cd "$ROOT/web"
NEEDS_BUILD=0
if [ ! -f .next/BUILD_ID ] || find src -newer .next/BUILD_ID -print -quit 2>/dev/null | grep -q .; then
  NEEDS_BUILD=1
fi
WEB_PID="$(lsof -tiTCP:"${WEB_PORT}" -sTCP:LISTEN 2>/dev/null || true)"
# A running "next start" loaded its routes into memory at its own startup -
# a fresher .next on disk (e.g. a rebuild while it kept running) never
# reaches it without a restart, so staleness is relative to when THIS
# process started, not just to whether .next itself needs rebuilding.
PROCESS_STALE=0
if [ -n "$WEB_PID" ]; then
  WEB_START_EPOCH="$(ps -o lstart= -p "$WEB_PID" 2>/dev/null | xargs -I{} date -j -f "%a %b %d %T %Y" "{}" +%s 2>/dev/null || echo 0)"
  BUILD_EPOCH="$(stat -f %m .next/BUILD_ID 2>/dev/null || echo 0)"
  if [ "$NEEDS_BUILD" = 1 ] || { [ "$WEB_START_EPOCH" -gt 0 ] && [ "$BUILD_EPOCH" -gt "$WEB_START_EPOCH" ]; }; then
    PROCESS_STALE=1
  fi
fi
if [ -n "$WEB_PID" ] && [ "$PROCESS_STALE" = 1 ]; then
  log "frontend on :${WEB_PORT} (pid $WEB_PID) predates the current build - stopping it"
  kill "$WEB_PID" 2>/dev/null || true
  for _ in $(seq 1 10); do lsof -tiTCP:"${WEB_PORT}" -sTCP:LISTEN >/dev/null 2>&1 || break; sleep 1; done
  WEB_PID=""
fi
if [ -n "$WEB_PID" ]; then
  log "frontend already listening on :${WEB_PORT} and up to date, leaving it"
else
  if [ "$NEEDS_BUILD" = 1 ]; then
    log "building the frontend (next build)"
    npm run build
  else
    log ".next is up to date, skipping build"
  fi
  log "starting the frontend on :${WEB_PORT}"
  PORT="${WEB_PORT}" nohup npm run start -- -p "${WEB_PORT}" > "$ROOT/var/web.log" 2>&1 &
  disown
fi
cd "$ROOT"

log "waiting for frontend health"
for _ in $(seq 1 30); do
  curl -s -o /dev/null "${WEB_BASE}/" 2>/dev/null && break
  sleep 1
done

log "pre-warming every page"
HERO_PL="3010 2217"
HERO_DEPOT="WD-A"
HERO_PROPOSAL_ID=$("$VENV_PY" -c "
import sqlite3
try:
    conn = sqlite3.connect('$ROOT/var/sanchay.db')
    conn.row_factory = sqlite3.Row
    row = conn.execute(\"SELECT id FROM sanchay_proposal WHERE pl_number = '${HERO_PL}' AND depot_code = '${HERO_DEPOT}' ORDER BY id DESC LIMIT 1\").fetchone()
    print(row['id'] if row else '')
except Exception:
    print('')
")

ROUTES=(
  "/"
  "/exceptions"
  "/items"
  "/depots"
  "/run"
  "/accuracy"
  "/policy"
  "/sources"
  "/proposals"
  "/audit"
  "/analytics/inventory"
  "/analytics/abc-ved"
  "/analytics/consumption"
  "/analytics/vendors"
  "/analytics/orders"
  "/analytics/impact"
)
if [ -n "$HERO_PROPOSAL_ID" ]; then
  ROUTES+=("/proposals/${HERO_PROPOSAL_ID}")
fi
ENCODED_PL=$(printf '%s' "$HERO_PL" | sed 's/ /%20/g')
ROUTES+=("/items/${ENCODED_PL}/${HERO_DEPOT}")

for route in "${ROUTES[@]}"; do
  CODE=$(curl -s -o /dev/null -w '%{http_code}' "${WEB_BASE}${route}")
  log "warmed ${route} -> ${CODE}"
done

log "Sanchay is up:"
log "  frontend  ${WEB_BASE}"
log "  backend   ${API_BASE}  (${API_BASE}/docs for the full API)"
