"""Purti in-process stand-in (Board 3 S5.11): lead-time mean, spread,
and late share by vendor group and item family, computed from real
closed PO + receipt history (ireps_orders.csv joined to
imms_receipts.csv by po_no) - not from the generator's own
vendors.csv lead-time parameters, which are the answer key the real
POs were drawn from, not a real signal this module may read. The
caller holds the built index for the whole run rather than re-querying
per pair (Board 3: "cached per run").
"""

from __future__ import annotations

import csv
import datetime as dt
from pathlib import Path

FALLBACK_MEAN_DAYS = 45.0
FALLBACK_SD_FRACTION = 0.20
FALLBACK_LATE_SHARE = 0.15


def load_po_lead_times(data_dir: Path) -> list[dict]:
    """Joins ireps_orders.csv to imms_receipts.csv by po_no, keeping
    each PO's full-delivery date (its latest receipt) - a PO with no
    receipt yet (still open) contributes no lead-time observation."""
    with (data_dir / "ireps_orders.csv").open(newline="") as f:
        orders = {r["po_no"]: r for r in csv.DictReader(f)}

    received_by_po: dict[str, dt.date] = {}
    with (data_dir / "imms_receipts.csv").open(newline="") as f:
        for r in csv.DictReader(f):
            received_on = dt.date.fromisoformat(r["received_on"])
            po = r["po_no"]
            if po not in received_by_po or received_on > received_by_po[po]:
                received_by_po[po] = received_on

    rows = []
    for po, order in orders.items():
        if po not in received_by_po:
            continue
        ordered_on = dt.date.fromisoformat(order["ordered_on"])
        promised_on = dt.date.fromisoformat(order["promised_on"])
        received_on = received_by_po[po]
        rows.append({
            "vendor_name": order["vendor_name"], "pl_number": order["pl_number"],
            "lead_days": (received_on - ordered_on).days, "late": received_on > promised_on,
        })
    return rows
