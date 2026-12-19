from pathlib import Path

from wayam_sanchay.purti import (
    build_lead_time_index,
    build_vendor_lead_time_index,
    latest_po_vendor_by_pair,
    lead_time_for_pair,
    load_po_lead_times,
    load_vendor_groups,
)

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


def test_load_vendor_groups_against_the_real_generated_data():
    groups = load_vendor_groups(DATA_DIR)
    assert groups["Vendor 1001"] == "VG1"


def test_build_lead_time_index_hand_worked_mean_and_late_share():
    rows = [
        {"vendor_name": "V1", "pl_number": "PL1", "lead_days": 10, "late": False},
        {"vendor_name": "V1", "pl_number": "PL1", "lead_days": 20, "late": True},
    ]
    vendor_groups = {"V1": "VG1"}
    items_by_pl = {"PL1": {"family": "Hoses and pipes"}}
    index = build_lead_time_index(rows, vendor_groups, items_by_pl)
    stats = index[("VG1", "Hoses and pipes")]
    assert stats["mean_days"] == 15.0
    assert stats["late_share"] == 0.5
    assert stats["n"] == 2


def test_build_vendor_lead_time_index_hand_worked():
    rows = [
        {"vendor_name": "Vendor 1042", "pl_number": "PL1", "lead_days": 10, "late": False},
        {"vendor_name": "Vendor 1042", "pl_number": "PL1", "lead_days": 20, "late": True},
    ]
    items_by_pl = {"PL1": {"family": "Hoses and pipes"}}
    index = build_vendor_lead_time_index(rows, items_by_pl)
    stats = index[("Vendor 1042", "Hoses and pipes")]
    assert stats["mean_days"] == 15.0
    assert stats["n"] == 2


def test_lead_time_for_pair_prefers_the_vendor_tier():
    vendor_index = {("Vendor 1042", "Hoses and pipes"): {"mean_days": 10.0, "sd_days": 2.0, "late_share": 0.1, "n": 5}}
    group_index = {("VG1", "Hoses and pipes"): {"mean_days": 15.0, "sd_days": 5.0, "late_share": 0.5, "n": 2}}
    result = lead_time_for_pair("Vendor 1042", "VG1", "Hoses and pipes", vendor_index, group_index)
    assert result["source"] == "purti"
    assert result["mean_days"] == 10.0


def test_lead_time_for_pair_falls_back_to_vendor_group_tier():
    group_index = {("VG1", "Hoses and pipes"): {"mean_days": 15.0, "sd_days": 5.0, "late_share": 0.5, "n": 2}}
    result = lead_time_for_pair("Vendor 9999", "VG1", "Hoses and pipes", {}, group_index)
    assert result["source"] == "purti_vendor_group"
    assert result["mean_days"] == 15.0


def test_lead_time_for_pair_falls_back_to_the_fixed_figure_when_both_tiers_miss():
    result = lead_time_for_pair("Vendor 9999", "VG9", "Nothing", {}, {})
    assert result["source"] == "fallback"
    assert result["mean_days"] == 45.0
    assert result["sd_days"] == 9.0  # 20% of 45
    assert "warning" in result


def test_latest_po_vendor_by_pair_hand_worked(tmp_path):
    _write_csv(
        tmp_path / "ireps_orders.csv",
        [
            {"po_no": "PO-OLD", "pl_number": "PL1", "depot_code": "D", "vendor_name": "V-old", "qty": "1", "ordered_on": "2025-01-01", "promised_on": "2025-01-20", "due_on": "2025-01-20", "status": "closed"},
            {"po_no": "PO-NEW", "pl_number": "PL1", "depot_code": "D", "vendor_name": "V-new", "qty": "1", "ordered_on": "2026-06-01", "promised_on": "2026-06-20", "due_on": "2026-06-20", "status": "open"},
        ],
        ["po_no", "pl_number", "depot_code", "vendor_name", "qty", "ordered_on", "promised_on", "due_on", "status"],
    )
    result = latest_po_vendor_by_pair(tmp_path)
    assert result[("PL1", "D")] == "V-new"
