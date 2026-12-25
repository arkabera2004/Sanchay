"""Data intake: loaders with a column-mapping layer, then cleaning and
pattern labelling (Board 4 steps 1-2, Board 3). The column maps are the
only thing that needs to change when real CRIS extracts replace the
synthetic generator's CSVs — everything downstream reads the internal
(mapped) column names only.
"""

from __future__ import annotations

import csv
import datetime as dt
from pathlib import Path

from wayam_sanchay.store import get_connection

# internal_name -> source_csv_column. Identity today (we wrote both sides of
# this mapping in data/sanchay/generate.py); only this dict changes when a
# real CRIS extract's own column names differ.
COLUMN_MAPS: dict[str, dict[str, str]] = {
    "depots.csv": {"code": "code", "name": "name", "division": "division", "kind": "kind", "wagons_based": "wagons_based"},
    "vendors.csv": {
        "name": "name", "vendor_group": "vendor_group", "families": "families", "state": "state",
        "mean_lead_time_days": "mean_lead_time_days", "lead_time_spread_days": "lead_time_spread_days",
        "late_share": "late_share", "unreliable": "unreliable",
    },
    "items.csv": {
        "pl_number": "pl_number", "description": "description", "family": "family", "criticality": "criticality",
        "unit": "unit", "pack_size": "pack_size", "unit_rate_rs": "unit_rate_rs", "wagon_use": "wagon_use",
        "vendor_group": "vendor_group", "introduced_on": "introduced_on",
    },
    "item_depot.csv": {
        "pl_number": "pl_number", "depot_code": "depot_code", "stocked_since": "stocked_since", "bin": "bin",
        "pattern": "pattern", "aac_on_record": "aac_on_record", "aac_set_on": "aac_set_on",
    },
    "imms_stock_today.csv": {"pl_number": "pl_number", "depot_code": "depot_code", "on_hand": "on_hand"},
    "ireps_orders.csv": {
        "po_no": "po_no", "pl_number": "pl_number", "depot_code": "depot_code", "vendor_name": "vendor_name",
        "qty": "qty", "ordered_on": "ordered_on", "promised_on": "promised_on", "due_on": "due_on", "status": "status",
    },
    "imms_stock_monthend.csv": {
        "pl_number": "pl_number", "depot_code": "depot_code", "month": "month",
        "on_hand": "on_hand", "days_at_zero": "days_at_zero",
    },
    "imms_receipts.csv": {
        "po_no": "po_no", "pl_number": "pl_number", "depot_code": "depot_code",
        "received_on": "received_on", "qty": "qty",
    },
    "fleet_holdings.csv": {"depot_code": "depot_code", "month": "month", "wagons_based": "wagons_based"},
    "overhaul_schedule.csv": {"depot_code": "depot_code", "month": "month", "wagons_due": "wagons_due"},
}


class DataIntakeError(Exception):
    """Raised by data_intake when a required source is missing or stale."""


def read_mapped_csv(path: Path, column_map: dict[str, str]) -> list[dict]:
    if not path.exists():
        raise DataIntakeError(f"missing source file: {path.name}")
    with path.open(newline="") as f:
        reader = csv.DictReader(f)
        return [{internal: row[source] for internal, source in column_map.items()} for row in reader]


def check_freshness(data_dir: Path, as_of: dt.date, max_age_hours: int = 26) -> None:
    """Reads variants/<name>/extract_status.json style freshness info when
    present (data_intake's own tests use the three S2.19 variants); on the
    normal (non-variant) dataset there's no extract_status.json, so this is
    a no-op — the CSVs themselves are always "fresh" in that case."""
    status_path = data_dir / "extract_status.json"
    if not status_path.exists():
        return
    import json

    status = json.loads(status_path.read_text())
    if not status:
        raise DataIntakeError("no source has ever been extracted")
    for source, info in status.items():
        last_extract = dt.date.fromisoformat(info["last_extract"])
        age_hours = (as_of - last_extract).days * 24
        if age_hours > max_age_hours:
            raise DataIntakeError(f"{source} extract is {age_hours}h old (> {max_age_hours}h)")
        if info.get("rows", 0) == 0:
            raise DataIntakeError(f"{source} extract came back with zero rows")


def load_all(data_dir: Path) -> dict[str, list[dict]]:
    """Reads every mapped source CSV. Raises DataIntakeError naming the
    missing source if one isn't there."""
    return {name: read_mapped_csv(data_dir / name, mapping) for name, mapping in COLUMN_MAPS.items()}


def store_reference_tables(data_dir: Path) -> dict[str, int]:
    """Loads depots/vendors/items/item_depot/stock_today/orders into the
    sanchay_* tables. Returns a row-count dict for data_intake's own log."""
    tables = load_all(data_dir)
    conn = get_connection()
    counts = {}
    try:
        for row in tables["depots.csv"]:
            conn.execute(
                "INSERT OR REPLACE INTO sanchay_depots (code, name, division, kind, wagons_based) VALUES (?,?,?,?,?)",
                (row["code"], row["name"], row["division"], row["kind"], int(row["wagons_based"])),
            )
        counts["depots"] = len(tables["depots.csv"])

        for row in tables["vendors.csv"]:
            conn.execute(
                "INSERT OR REPLACE INTO sanchay_vendors "
                "(name, vendor_group, families, state, mean_lead_time_days, lead_time_spread_days, late_share, unreliable) "
                "VALUES (?,?,?,?,?,?,?,?)",
                (
                    row["name"], row["vendor_group"], row["families"], row["state"],
                    float(row["mean_lead_time_days"]), float(row["lead_time_spread_days"]),
                    float(row["late_share"]), 1 if row["unreliable"] == "True" else 0,
                ),
            )
        counts["vendors"] = len(tables["vendors.csv"])

        for row in tables["items.csv"]:
            conn.execute(
                "INSERT OR REPLACE INTO sanchay_items "
                "(pl_number, description, family, criticality, unit, pack_size, unit_rate_rs, wagon_use, vendor_group, introduced_on) "
                "VALUES (?,?,?,?,?,?,?,?,?,?)",
                (
                    row["pl_number"], row["description"], row["family"], row["criticality"], row["unit"],
                    int(row["pack_size"]), float(row["unit_rate_rs"]), row["wagon_use"], row["vendor_group"],
                    row["introduced_on"],
                ),
            )
        counts["items"] = len(tables["items.csv"])

        for row in tables["item_depot.csv"]:
            conn.execute(
                "INSERT OR REPLACE INTO sanchay_item_depot "
                "(pl_number, depot_code, stocked_since, bin, pattern, aac_on_record, aac_set_on) VALUES (?,?,?,?,?,?,?)",
                (
                    row["pl_number"], row["depot_code"], row["stocked_since"], row["bin"], row["pattern"],
                    float(row["aac_on_record"]) if row["aac_on_record"] else None, row["aac_set_on"] or None,
                ),
            )
        counts["item_depot"] = len(tables["item_depot.csv"])

        for row in tables["imms_stock_today.csv"]:
            conn.execute(
                "INSERT OR REPLACE INTO sanchay_stock_today (pl_number, depot_code, on_hand) VALUES (?,?,?)",
                (row["pl_number"], row["depot_code"], float(row["on_hand"])),
            )
        counts["stock_today"] = len(tables["imms_stock_today.csv"])

        for row in tables["ireps_orders.csv"]:
            conn.execute(
                "INSERT OR REPLACE INTO sanchay_orders "
                "(po_no, pl_number, depot_code, vendor_name, qty, ordered_on, promised_on, due_on, status) "
                "VALUES (?,?,?,?,?,?,?,?,?)",
                (
                    row["po_no"], row["pl_number"], row["depot_code"], row["vendor_name"], float(row["qty"]),
                    row["ordered_on"], row["promised_on"], row["due_on"], row["status"],
                ),
            )
        counts["orders"] = len(tables["ireps_orders.csv"])

        conn.executemany(
            "INSERT OR REPLACE INTO sanchay_an_month_end_stock (pl_number, depot_code, month, on_hand, days_at_zero) VALUES (?,?,?,?,?)",
            [
                (r["pl_number"], r["depot_code"], r["month"], float(r["on_hand"]), int(r["days_at_zero"]))
                for r in tables["imms_stock_monthend.csv"]
            ],
        )
        counts["month_end_stock"] = len(tables["imms_stock_monthend.csv"])

        conn.execute("DELETE FROM sanchay_an_receipts")
        conn.executemany(
            "INSERT INTO sanchay_an_receipts (po_no, pl_number, depot_code, received_on, qty) VALUES (?,?,?,?,?)",
            [
                (r["po_no"], r["pl_number"], r["depot_code"], r["received_on"], float(r["qty"]))
                for r in tables["imms_receipts.csv"]
            ],
        )
        counts["receipts"] = len(tables["imms_receipts.csv"])

        conn.executemany(
            "INSERT OR REPLACE INTO sanchay_an_fleet_holdings (depot_code, month, wagons_based) VALUES (?,?,?)",
            [(r["depot_code"], r["month"], int(r["wagons_based"])) for r in tables["fleet_holdings.csv"]],
        )
        counts["fleet_holdings"] = len(tables["fleet_holdings.csv"])

        conn.executemany(
            "INSERT OR REPLACE INTO sanchay_an_overhaul_schedule (depot_code, month, wagons_due) VALUES (?,?,?)",
            [(r["depot_code"], r["month"], int(r["wagons_due"])) for r in tables["overhaul_schedule.csv"]],
        )
        counts["overhaul_schedule"] = len(tables["overhaul_schedule.csv"])

        conn.commit()
    finally:
        conn.close()
    return counts
