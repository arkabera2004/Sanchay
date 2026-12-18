"""Three connector-failure variants (Board 5 S2.19), used by Stage 3's
data_intake step's own tests (fails if a source is missing or its newest
extract is > 26h old). Each variant is a small `extract_status.json`
recording each source's last successful extract time and row count — not a
full duplicate of the ~1.2M-row dataset, since the connector only reads
freshness/presence metadata, not the transactional rows themselves.
"""

from __future__ import annotations

import datetime as dt
import json
from pathlib import Path


def write_variants(out: Path, as_of: dt.date) -> None:
    variants_dir = out / "variants"

    # udm_f_empty: the UDM extract ran but came back with zero rows.
    _write_status(
        variants_dir / "udm_f_empty",
        {
            "imms": {"last_extract": as_of.isoformat(), "rows": 1200000},
            "udm": {"last_extract": as_of.isoformat(), "rows": 0},
            "ireps": {"last_extract": as_of.isoformat(), "rows": 9410},
        },
    )

    # imms_stale: iMMS's newest extract is 2 days old (> 26h stale).
    stale_date = as_of - dt.timedelta(days=2)
    _write_status(
        variants_dir / "imms_stale",
        {
            "imms": {"last_extract": stale_date.isoformat(), "rows": 1200000},
            "udm": {"last_extract": as_of.isoformat(), "rows": 650000},
            "ireps": {"last_extract": as_of.isoformat(), "rows": 9410},
        },
    )

    # empty_first_use: nothing has ever been connected.
    _write_status(variants_dir / "empty_first_use", {})


def _write_status(variant_dir: Path, status: dict) -> None:
    variant_dir.mkdir(parents=True, exist_ok=True)
    (variant_dir / "extract_status.json").write_text(json.dumps(status, indent=2))
