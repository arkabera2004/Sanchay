"""Point the test suite at its own sqlite file, never the dev server's sanchay.db.

Several tests (test_seed.py, test_golden_brake_block.py, test_api.py) call the
real seed()/run_weekly(), which operate on whatever sanchay.db the configured
engine points at. Without this, running pytest while ./scripts/dev.sh's
backend is up wipes the live dev database out from under it. Must run before
any `sanchay.*` module is imported, so it's set at conftest collection time.
"""

import os

os.environ.setdefault("DATABASE_URL", "sqlite:///./.test-sanchay.db")

import sanchay.models  # noqa: E402,F401 — registers models on Base before create_all
from sanchay.db import Base, engine  # noqa: E402 — must follow the env var above

Base.metadata.create_all(bind=engine)
