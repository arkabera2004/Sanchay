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
import math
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


def load_vendor_groups(data_dir: Path) -> dict[str, str]:
    """{vendor_name: vendor_group} - a specific item isn't tied to one
    vendor (items.csv only names a `vendor_group`), so lead-time stats
    are grouped by vendor group, not individual vendor name."""
    with (data_dir / "vendors.csv").open(newline="") as f:
        return {r["name"]: r["vendor_group"] for r in csv.DictReader(f)}


def build_lead_time_index(
    po_rows: list[dict], vendor_groups: dict[str, str], items_by_pl: dict[str, dict],
) -> dict[tuple[str, str], dict]:
    """{(vendor_group, family): {mean_days, sd_days, late_share, n}},
    aggregated from real PO lead-time observations."""
    groups: dict[tuple[str, str], list[dict]] = {}
    for row in po_rows:
        vendor_group = vendor_groups.get(row["vendor_name"], "unknown")
        family = items_by_pl.get(row["pl_number"], {}).get("family", "unknown")
        groups.setdefault((vendor_group, family), []).append(row)

    index = {}
    for key, rows in groups.items():
        days = [r["lead_days"] for r in rows]
        mean = sum(days) / len(days)
        if len(days) > 1:
            variance = sum((d - mean) ** 2 for d in days) / (len(days) - 1)
            sd = math.sqrt(variance)
        else:
            sd = mean * FALLBACK_SD_FRACTION
        late_share = sum(1 for r in rows if r["late"]) / len(rows)
        index[key] = {"mean_days": mean, "sd_days": max(sd, 1.0), "late_share": late_share, "n": len(rows)}
    return index


def lead_time_for_pair(vendor_group: str, family: str, index: dict[tuple[str, str], dict]) -> dict:
    """The (vendor_group, family) lookup, or a fixed fallback + a
    warning if Purti has no observations for this combination (Board
    3: "fallback: PO lead time with sd 20% of it")."""
    stats = index.get((vendor_group, family))
    if stats is not None:
        return {**stats, "source": "purti"}
    return {
        "mean_days": FALLBACK_MEAN_DAYS, "sd_days": FALLBACK_MEAN_DAYS * FALLBACK_SD_FRACTION,
        "late_share": FALLBACK_LATE_SHARE, "n": 0, "source": "fallback",
        "warning": f"no Purti lead-time observations for vendor_group={vendor_group!r} family={family!r}",
    }
