#!/usr/bin/env bash
# Stops only the demo's own 8020 (backend) and 3020 (frontend)
# processes. Never touches 8010/3010 or anything else.
set -euo pipefail

log() { printf '[demo_stop] %s\n' "$1"; }

for PORT in 8020 3020; do
  PIDS=$(lsof -tiTCP:"${PORT}" -sTCP:LISTEN 2>/dev/null || true)
  if [ -n "$PIDS" ]; then
    log "stopping :${PORT} (pid ${PIDS})"
    kill $PIDS 2>/dev/null || true
  else
    log ":${PORT} was not running"
  fi
done
