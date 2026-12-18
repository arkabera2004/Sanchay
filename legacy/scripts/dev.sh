#!/usr/bin/env bash
# Start the whole Sanchay stack for local development: backend on :8010,
# frontend on :3001. Seeds + runs weekly once if no DB exists yet.
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BACKEND_DIR="$ROOT_DIR/backend"
FRONTEND_DIR="$ROOT_DIR/frontend"
BACKEND_PORT=8010
FRONTEND_PORT=3001

cd "$BACKEND_DIR"
if [ ! -d .venv ]; then
  echo "No backend/.venv found — run the setup steps in README.md first." >&2
  exit 1
fi
# shellcheck disable=SC1091
source .venv/bin/activate

if [ ! -f sanchay.db ]; then
  echo "No sanchay.db found — seeding and running the weekly pipeline..."
  python -m sanchay seed
  python -m sanchay run --weekly
fi

echo "Starting backend on :$BACKEND_PORT..."
uvicorn sanchay.api.main:app --reload --port "$BACKEND_PORT" &
BACKEND_PID=$!

cleanup() {
  echo "Stopping backend (pid $BACKEND_PID) and frontend (pid ${FRONTEND_PID:-none})..."
  kill "$BACKEND_PID" 2>/dev/null || true
  [ -n "${FRONTEND_PID:-}" ] && kill "$FRONTEND_PID" 2>/dev/null || true
}
trap cleanup EXIT INT TERM

echo "Waiting for backend /health..."
for _ in $(seq 1 30); do
  if curl -s "http://localhost:$BACKEND_PORT/health" > /dev/null 2>&1; then
    break
  fi
  sleep 0.5
done

cd "$FRONTEND_DIR"
echo "Starting frontend on :$FRONTEND_PORT..."
NEXT_PUBLIC_API_URL="http://localhost:$BACKEND_PORT" npx next dev -p "$FRONTEND_PORT" &
FRONTEND_PID=$!

echo ""
echo "Backend:  http://localhost:$BACKEND_PORT (docs at /docs)"
echo "Frontend: http://localhost:$FRONTEND_PORT"
echo "Press Ctrl-C to stop both."

wait
