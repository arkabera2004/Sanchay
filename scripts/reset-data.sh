#!/usr/bin/env bash
# Reseed the backend DB and re-run the weekly pipeline. Safe to run while
# dev.sh's backend is up — it reuses the same sqlite file.
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR/backend"
# shellcheck disable=SC1091
source .venv/bin/activate

python -m sanchay seed
python -m sanchay run --weekly
echo "Reseeded and ran weekly."
