from pathlib import Path

from wayam_sanchay.purti import load_po_lead_times

DATA_DIR = Path(__file__).parent.parent.parent / "data" / "sanchay"


def _write_csv(path: Path, rows: list[dict], fieldnames: list[str]) -> None:
    import csv

    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def test_load_po_lead_times_hand_worked(tmp_path):
    _write_csv(
        tmp_path / "ireps_orders.csv",
        [{"po_no": "PO-1", "pl_number": "PL1", "depot_code": "D", "vendor_name": "V1", "qty": "10", "ordered_on": "2026-01-01", "promised_on": "2026-01-20", "due_on": "2026-01-20", "status": "closed"}],
        ["po_no", "pl_number", "depot_code", "vendor_name", "qty", "ordered_on", "promised_on", "due_on", "status"],
    )
    _write_csv(
        tmp_path / "imms_receipts.csv",
        [{"po_no": "PO-1", "pl_number": "PL1", "depot_code": "D", "received_on": "2026-01-25", "qty": "10"}],
        ["po_no", "pl_number", "depot_code", "received_on", "qty"],
    )
    rows = load_po_lead_times(tmp_path)
    assert len(rows) == 1
    assert rows[0]["lead_days"] == 24  # Jan 1 -> Jan 25
    assert rows[0]["late"] is True  # received after the 20th


def test_load_po_lead_times_skips_pos_with_no_receipt_yet(tmp_path):
    _write_csv(
        tmp_path / "ireps_orders.csv",
        [{"po_no": "PO-OPEN", "pl_number": "PL1", "depot_code": "D", "vendor_name": "V1", "qty": "10", "ordered_on": "2026-01-01", "promised_on": "2026-01-20", "due_on": "2026-01-20", "status": "open"}],
        ["po_no", "pl_number", "depot_code", "vendor_name", "qty", "ordered_on", "promised_on", "due_on", "status"],
    )
    _write_csv(tmp_path / "imms_receipts.csv", [], ["po_no", "pl_number", "depot_code", "received_on", "qty"])
    assert load_po_lead_times(tmp_path) == []


def test_load_po_lead_times_keeps_the_latest_receipt_for_a_partial_delivery(tmp_path):
    _write_csv(
        tmp_path / "ireps_orders.csv",
        [{"po_no": "PO-2", "pl_number": "PL1", "depot_code": "D", "vendor_name": "V1", "qty": "10", "ordered_on": "2026-01-01", "promised_on": "2026-01-20", "due_on": "2026-01-20", "status": "closed"}],
        ["po_no", "pl_number", "depot_code", "vendor_name", "qty", "ordered_on", "promised_on", "due_on", "status"],
    )
    _write_csv(
        tmp_path / "imms_receipts.csv",
        [
            {"po_no": "PO-2", "pl_number": "PL1", "depot_code": "D", "received_on": "2026-01-10", "qty": "5"},
            {"po_no": "PO-2", "pl_number": "PL1", "depot_code": "D", "received_on": "2026-01-15", "qty": "5"},
        ],
        ["po_no", "pl_number", "depot_code", "received_on", "qty"],
    )
    rows = load_po_lead_times(tmp_path)
    assert rows[0]["lead_days"] == 14  # Jan 1 -> the LATER Jan 15 receipt, not the first


def test_load_po_lead_times_against_the_real_generated_data():
    rows = load_po_lead_times(DATA_DIR)
    assert len(rows) > 1000
    assert all(r["lead_days"] >= 0 for r in rows)
    assert all(isinstance(r["late"], bool) for r in rows)
