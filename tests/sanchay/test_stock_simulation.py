import csv
import subprocess
import sys
from pathlib import Path

GENERATOR = Path(__file__).parent.parent.parent / "data" / "sanchay" / "generate.py"


def _run_generator(out_dir: Path) -> None:
    subprocess.run([sys.executable, str(GENERATOR), "--out", str(out_dir)], check=True, capture_output=True)


def _read_csv(path: Path) -> list[dict]:
    with path.open() as f:
        return list(csv.DictReader(f))


def test_stock_never_negative(tmp_path):
    _run_generator(tmp_path)
    monthend = _read_csv(tmp_path / "imms_stock_monthend.csv")
    assert all(float(r["on_hand"]) >= 0 for r in monthend)


def test_receipts_never_exceed_ordered_qty(tmp_path):
    _run_generator(tmp_path)
    orders = {o["po_no"]: float(o["qty"]) for o in _read_csv(tmp_path / "ireps_orders.csv")}
    receipts = _read_csv(tmp_path / "imms_receipts.csv")
    received_by_po: dict[str, float] = {}
    for r in receipts:
        received_by_po[r["po_no"]] = received_by_po.get(r["po_no"], 0) + float(r["qty"])
    for po_no, received in received_by_po.items():
        assert received <= orders[po_no] * 1.05, f"{po_no} received {received} > ordered {orders[po_no]}"


def test_order_and_receipt_counts_are_in_the_right_order_of_magnitude(tmp_path):
    _run_generator(tmp_path)
    orders = _read_csv(tmp_path / "ireps_orders.csv")
    receipts = _read_csv(tmp_path / "imms_receipts.csv")
    # Spec: ireps_orders.csv ~9,410, imms_receipts.csv ~21,000 — real stochastic
    # simulation, so checked within a wide band rather than an exact count.
    assert 8000 <= len(orders) <= 11000
    assert 17000 <= len(receipts) <= 24000


def test_groundtruth_events_are_a_small_minority_of_pair_months(tmp_path):
    _run_generator(tmp_path)
    pairs = _read_csv(tmp_path / "item_depot.csv")
    events = _read_csv(tmp_path / "groundtruth_events.csv")
    pair_months = len(pairs) * 36
    share = len(events) / pair_months
    assert 0.01 <= share <= 0.08, f"groundtruth share {share:.3f} out of expected band"
