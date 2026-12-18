import csv
from pathlib import Path


def _read_csv(path: Path) -> list[dict]:
    with path.open() as f:
        return list(csv.DictReader(f))


def test_stock_never_negative(generated_data_dir):
    monthend = _read_csv(generated_data_dir / "imms_stock_monthend.csv")
    assert all(float(r["on_hand"]) >= 0 for r in monthend)


def test_receipts_never_exceed_ordered_qty(generated_data_dir):
    orders = {o["po_no"]: float(o["qty"]) for o in _read_csv(generated_data_dir / "ireps_orders.csv")}
    receipts = _read_csv(generated_data_dir / "imms_receipts.csv")
    received_by_po: dict[str, float] = {}
    for r in receipts:
        received_by_po[r["po_no"]] = received_by_po.get(r["po_no"], 0) + float(r["qty"])
    for po_no, received in received_by_po.items():
        assert received <= orders[po_no] * 1.05, f"{po_no} received {received} > ordered {orders[po_no]}"


def test_order_and_receipt_counts_are_in_the_right_order_of_magnitude(generated_data_dir):
    orders = _read_csv(generated_data_dir / "ireps_orders.csv")
    receipts = _read_csv(generated_data_dir / "imms_receipts.csv")
    # Spec: ireps_orders.csv ~9,410, imms_receipts.csv ~21,000 — real stochastic
    # simulation, so checked within a wide band rather than an exact count.
    assert 8000 <= len(orders) <= 11000
    assert 17000 <= len(receipts) <= 24000


def test_groundtruth_events_are_a_small_minority_of_pair_months(generated_data_dir):
    pairs = _read_csv(generated_data_dir / "item_depot.csv")
    events = _read_csv(generated_data_dir / "groundtruth_events.csv")
    pair_months = len(pairs) * 36
    share = len(events) / pair_months
    assert 0.01 <= share <= 0.08, f"groundtruth share {share:.3f} out of expected band"


def test_every_groundtruth_stockout_event_has_days_at_zero(generated_data_dir):
    monthend_by_key = {
        (r["pl_number"], r["depot_code"], r["month"]): int(r["days_at_zero"])
        for r in _read_csv(generated_data_dir / "imms_stock_monthend.csv")
    }
    events = _read_csv(generated_data_dir / "groundtruth_events.csv")
    for e in events:
        key = (e["pl_number"], e["depot_code"], e["month"])
        assert monthend_by_key.get(key, 0) > 0, f"{key} is a lost-demand month with days_at_zero == 0"
