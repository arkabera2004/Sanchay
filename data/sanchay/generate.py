#!/usr/bin/env python3
"""Sanchay synthetic data generator (Board 5). Deterministic — seed 73.

Run with: python data/sanchay/generate.py [--out data/sanchay]
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import random
from pathlib import Path

from genlib.entities import build_depots, build_item_depot_pairs, build_items, build_vendors

SEED = 73
AS_OF = dt.datetime(2026, 12, 7, 2, 10, tzinfo=dt.timezone(dt.timedelta(hours=5, minutes=30)))


def _write_csv(path: Path, rows: list[dict], fieldnames: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def write_depots(out: Path, depots) -> None:
    rows = [
        {"code": d.code, "name": d.name, "division": d.division, "kind": d.kind, "wagons_based": d.wagons_based}
        for d in depots
    ]
    _write_csv(out / "depots.csv", rows, ["code", "name", "division", "kind", "wagons_based"])


def write_vendors(out: Path, vendors) -> None:
    rows = [
        {
            "name": v.name, "vendor_group": v.vendor_group, "families": "|".join(v.families),
            "state": v.state, "mean_lead_time_days": v.mean_lead_time_days,
            "lead_time_spread_days": v.lead_time_spread_days, "late_share": v.late_share,
            "unreliable": v.unreliable,
        }
        for v in vendors
    ]
    _write_csv(
        out / "vendors.csv", rows,
        ["name", "vendor_group", "families", "state", "mean_lead_time_days", "lead_time_spread_days", "late_share", "unreliable"],
    )


def write_items(out: Path, items) -> None:
    rows = [
        {
            "pl_number": i.pl_number, "description": i.description, "family": i.family,
            "criticality": i.criticality, "unit": i.unit, "pack_size": i.pack_size,
            "unit_rate_rs": i.unit_rate_rs, "wagon_use": i.wagon_use, "vendor_group": i.vendor_group,
            "introduced_on": i.introduced_on.isoformat(),
        }
        for i in items
    ]
    _write_csv(
        out / "items.csv", rows,
        ["pl_number", "description", "family", "criticality", "unit", "pack_size", "unit_rate_rs", "wagon_use", "vendor_group", "introduced_on"],
    )


def write_item_depot(out: Path, pairs) -> None:
    rows = [
        {
            "pl_number": p.pl_number, "depot_code": p.depot_code, "stocked_since": p.stocked_since.isoformat(),
            "bin": p.bin, "pattern": p.pattern,
            "aac_on_record": p.aac_on_record, "aac_set_on": p.aac_set_on.isoformat() if p.aac_set_on else "",
        }
        for p in pairs
    ]
    _write_csv(out / "item_depot.csv", rows, ["pl_number", "depot_code", "stocked_since", "bin", "pattern", "aac_on_record", "aac_set_on"])


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="data/sanchay")
    args = parser.parse_args()
    out = Path(args.out)
    as_of_date = AS_OF.date()

    rng = random.Random(SEED)

    out.mkdir(parents=True, exist_ok=True)
    (out / "as_of.json").write_text(json.dumps({"as_of": AS_OF.isoformat(), "seed": SEED}, indent=2))

    depots = build_depots()
    vendors = build_vendors(rng)
    items = build_items(rng, as_of_date, vendors)
    pairs = build_item_depot_pairs(rng, depots, items, as_of_date)

    write_depots(out, depots)
    write_vendors(out, vendors)
    write_items(out, items)
    write_item_depot(out, pairs)

    print(f"depots={len(depots)} vendors={len(vendors)} items={len(items)} pairs={len(pairs)}")


if __name__ == "__main__":
    main()
