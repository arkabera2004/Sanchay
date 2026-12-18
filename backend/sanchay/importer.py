"""Round 4 R10: CSV importer for real CRIS data, ready for `DATA_MODE=cris`.

See docs/DATA_CONTRACT.md for the column spec per table, and docs/DECISIONS.md
for the PL-number format and import semantics (insert-only — re-running import
on the same directory will duplicate rows; this is a one-time data-load tool,
not a sync) chosen here.
"""

from __future__ import annotations

import csv
import datetime as dt
import json
import re
from dataclasses import dataclass, field
from pathlib import Path

from sqlalchemy.orm import Session

from sanchay.db import Base, engine, get_session
from sanchay.models import (
    AacRecord,
    Depot,
    FleetPlan,
    Issue,
    Item,
    LeadTimeObservation,
    PurchaseOrder,
    Receipt,
    StockPosition,
    Vendor,
)

PL_NUMBER_PATTERN = re.compile(r"^PL-\d{5}$")
LAST_IMPORT_REPORT_PATH = Path(__file__).parent.parent / ".last_import_report.json"


@dataclass
class ImportReport:
    rows_ok: dict[str, int] = field(default_factory=dict)
    rows_rejected: dict[str, int] = field(default_factory=dict)
    rejections: list[dict] = field(default_factory=list)

    def ok(self, table: str) -> None:
        self.rows_ok[table] = self.rows_ok.get(table, 0) + 1

    def reject(self, table: str, row_num: int, reason: str) -> None:
        self.rows_rejected[table] = self.rows_rejected.get(table, 0) + 1
        self.rejections.append({"table": table, "row": row_num, "reason": reason})

    def to_dict(self) -> dict:
        return {
            "imported_at": dt.datetime.now(dt.UTC).isoformat(),
            "rows_ok": self.rows_ok,
            "rows_rejected": self.rows_rejected,
            "rejections": self.rejections,
        }


def _parse_date(value: str | None) -> dt.date | None:
    try:
        return dt.date.fromisoformat((value or "").strip())
    except ValueError:
        return None


def _parse_float(value: str | None) -> float | None:
    try:
        return float(value)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return None


def _parse_int(value: str | None) -> int | None:
    try:
        return int(value)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return None


def _read_rows(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def validate_and_import(session: Session, data_dir: Path) -> ImportReport:  # noqa: C901 — one row-shape per table, not meaningfully splittable
    report = ImportReport()
    items_by_pl: dict[str, Item] = {}
    depots_by_code: dict[str, Depot] = {}
    vendors_by_name: dict[str, Vendor] = {}

    def resolve_item(row: dict, idx: int, table: str) -> Item | None:
        pl = (row.get("pl_number") or "").strip()
        item = items_by_pl.get(pl)
        if not item:
            report.reject(table, idx, f"unknown pl_number '{pl}' (not in items.csv or it was rejected)")
        return item

    def resolve_depot(row: dict, idx: int, table: str) -> Depot | None:
        code = (row.get("depot_code") or "").strip()
        depot = depots_by_code.get(code)
        if not depot:
            report.reject(table, idx, f"unknown depot_code '{code}' (not in depots.csv or it was rejected)")
        return depot

    items_path = data_dir / "items.csv"
    if items_path.exists():
        for idx, row in enumerate(_read_rows(items_path), start=1):
            pl = (row.get("pl_number") or "").strip()
            if not PL_NUMBER_PATTERN.match(pl):
                report.reject("items", idx, f"pl_number '{pl}' is not an 8-character PL-NNNNN code")
                continue
            if row.get("criticality") not in ("vital", "essential", "desirable"):
                report.reject("items", idx, f"criticality '{row.get('criticality')}' not vital/essential/desirable")
                continue
            unit_price = _parse_float(row.get("unit_price"))
            if unit_price is None:
                report.reject("items", idx, "unit_price is not a number")
                continue
            item = Item(
                pl_number=pl, description=row.get("description", ""), category=row.get("category", ""),
                criticality=row["criticality"], unit=row.get("unit") or "nos",
                lot_size=_parse_int(row.get("lot_size")) or 1, unit_price=unit_price,
            )
            session.add(item)
            items_by_pl[pl] = item
            report.ok("items")
        session.flush()

    depots_path = data_dir / "depots.csv"
    if depots_path.exists():
        for idx, row in enumerate(_read_rows(depots_path), start=1):
            code = (row.get("code") or "").strip()
            if not code:
                report.reject("depots", idx, "code is required")
                continue
            depot = Depot(
                code=code, name=row.get("name", ""), zone=row.get("zone", ""),
                type=row.get("type") or "wagon depot",
                lat=_parse_float(row.get("lat")) or 0.0, lng=_parse_float(row.get("lng")) or 0.0,
            )
            session.add(depot)
            depots_by_code[code] = depot
            report.ok("depots")
        session.flush()

    vendors_path = data_dir / "vendors.csv"
    if vendors_path.exists():
        for idx, row in enumerate(_read_rows(vendors_path), start=1):
            name = (row.get("name") or "").strip()
            if not name:
                report.reject("vendors", idx, "name is required")
                continue
            vendor = Vendor(name=name, assumed_lead_time_days=_parse_int(row.get("assumed_lead_time_days")) or 45)
            session.add(vendor)
            vendors_by_name[name] = vendor
            report.ok("vendors")
        session.flush()

    sp_path = data_dir / "stock_positions.csv"
    if sp_path.exists():
        for idx, row in enumerate(_read_rows(sp_path), start=1):
            item, depot = resolve_item(row, idx, "stock_positions"), resolve_depot(row, idx, "stock_positions")
            date, on_hand = _parse_date(row.get("date")), _parse_float(row.get("on_hand"))
            if not item or not depot or date is None or on_hand is None:
                continue
            session.add(StockPosition(item_id=item.id, depot_id=depot.id, date=date, on_hand=on_hand, source_ref=row.get("source_ref") or "iMMS"))
            report.ok("stock_positions")

    issues_path = data_dir / "issues.csv"
    if issues_path.exists():
        for idx, row in enumerate(_read_rows(issues_path), start=1):
            item, depot = resolve_item(row, idx, "issues"), resolve_depot(row, idx, "issues")
            date, qty = _parse_date(row.get("date")), _parse_float(row.get("qty"))
            if not item or not depot or date is None or qty is None:
                continue
            session.add(Issue(item_id=item.id, depot_id=depot.id, date=date, qty=qty, source_ref=row.get("source_ref") or "UDM"))
            report.ok("issues")

    receipts_path = data_dir / "receipts.csv"
    if receipts_path.exists():
        for idx, row in enumerate(_read_rows(receipts_path), start=1):
            item, depot = resolve_item(row, idx, "receipts"), resolve_depot(row, idx, "receipts")
            date, qty = _parse_date(row.get("date")), _parse_float(row.get("qty"))
            if not item or not depot or date is None or qty is None:
                continue
            session.add(Receipt(item_id=item.id, depot_id=depot.id, date=date, qty=qty, source_ref=row.get("source_ref") or "iMMS"))
            report.ok("receipts")

    po_path = data_dir / "purchase_orders.csv"
    if po_path.exists():
        for idx, row in enumerate(_read_rows(po_path), start=1):
            item, depot = resolve_item(row, idx, "purchase_orders"), resolve_depot(row, idx, "purchase_orders")
            vendor_name = (row.get("vendor_name") or "").strip()
            vendor = vendors_by_name.get(vendor_name)
            if item and depot and not vendor:
                report.reject("purchase_orders", idx, f"unknown vendor_name '{vendor_name}'")
            due_date, qty, po_no = _parse_date(row.get("due_date")), _parse_float(row.get("qty")), (row.get("po_no") or "").strip()
            if not item or not depot or not vendor or due_date is None or qty is None or not po_no:
                continue
            session.add(PurchaseOrder(
                po_no=po_no, item_id=item.id, depot_id=depot.id, vendor_id=vendor.id,
                qty=qty, due_date=due_date, status=row.get("status") or "open",
            ))
            report.ok("purchase_orders")

    lto_path = data_dir / "lead_time_observations.csv"
    if lto_path.exists():
        for idx, row in enumerate(_read_rows(lto_path), start=1):
            item = resolve_item(row, idx, "lead_time_observations")
            vendor_name = (row.get("vendor_name") or "").strip()
            vendor = vendors_by_name.get(vendor_name)
            if item and not vendor:
                report.reject("lead_time_observations", idx, f"unknown vendor_name '{vendor_name}'")
            ordered, received = _parse_date(row.get("ordered")), _parse_date(row.get("received"))
            if not item or not vendor or ordered is None or received is None:
                continue
            session.add(LeadTimeObservation(vendor_id=vendor.id, item_id=item.id, ordered=ordered, received=received))
            report.ok("lead_time_observations")

    fp_path = data_dir / "fleet_plans.csv"
    if fp_path.exists():
        for idx, row in enumerate(_read_rows(fp_path), start=1):
            depot = resolve_depot(row, idx, "fleet_plans")
            month = _parse_date(row.get("month"))
            holdings, overhauls = _parse_int(row.get("holdings")), _parse_int(row.get("overhauls"))
            if not depot or month is None or holdings is None or overhauls is None:
                continue
            session.add(FleetPlan(depot_id=depot.id, month=month, holdings=holdings, overhauls=overhauls))
            report.ok("fleet_plans")

    aac_path = data_dir / "aac_records.csv"
    if aac_path.exists():
        for idx, row in enumerate(_read_rows(aac_path), start=1):
            item, depot = resolve_item(row, idx, "aac_records"), resolve_depot(row, idx, "aac_records")
            year, on_record_qty = _parse_int(row.get("year")), _parse_float(row.get("on_record_qty"))
            if not item or not depot or year is None or on_record_qty is None:
                continue
            session.add(AacRecord(item_id=item.id, depot_id=depot.id, year=year, on_record_qty=on_record_qty))
            report.ok("aac_records")

    session.commit()
    return report


def import_directory(data_dir: str) -> dict:
    path = Path(data_dir)
    if not path.is_dir():
        raise FileNotFoundError(f"{data_dir} is not a directory")
    Base.metadata.create_all(bind=engine)
    session = get_session()
    report = validate_and_import(session, path)
    report_dict = report.to_dict()
    report_json = json.dumps(report_dict, indent=2)
    (path / "import_report.json").write_text(report_json)
    LAST_IMPORT_REPORT_PATH.write_text(report_json)  # GET /data-status reads this fixed path
    return report_dict
