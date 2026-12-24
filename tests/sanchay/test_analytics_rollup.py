import sqlite3

import pytest
from wayam_sanchay.analytics import _ageing_bucket, rollup_abc_ved, rollup_inventory, rollup_vendors
from wayam_sanchay.store import SCHEMA

POLICY = {
    "max_cover_days_by_criticality": {
        "safety": {"value": 180}, "vital": {"value": 150}, "essential": {"value": 120}, "desirable": {"value": 90},
    },
    "analytics_thresholds": {
        "non_moving_months": {"value": 12},
        "slow_moving_max_months_with_issues": {"value": 3},
        "abc_split": {"value": [0.70, 0.90]},
        "mover_change_pct": {"value": 0.20},
        "vendor_band_avg_delay_days": {"value": [10, 15]},
    },
}

MONTHS_2026 = [f"2026-{m:02d}-01" for m in range(1, 13)]


@pytest.fixture
def conn():
    c = sqlite3.connect(":memory:")
    c.row_factory = sqlite3.Row
    c.executescript(SCHEMA)
    yield c
    c.close()


def _seed_item(conn, pl, family, criticality, unit_rate):
    conn.execute(
        "INSERT INTO sanchay_items (pl_number, description, family, criticality, unit, pack_size, unit_rate_rs, wagon_use, vendor_group, introduced_on) "
        "VALUES (?,?,?,?,'nos',1,?,'BCN','VG1','2020-01-01')",
        (pl, pl, family, criticality, unit_rate),
    )


def _seed_policy_row(conn, pl, depot, daily_rate, on_hand, reorder_point, is_exception):
    conn.execute(
        "INSERT INTO sanchay_stock_policy (pl_number, depot_code, daily_rate, days_of_cover, lead_time_days, sd_lead_time_days, "
        "lead_time_source, sd_daily, safety_stock, reorder_point, aac_proposed, on_hand, dues_on_time, is_exception) "
        "VALUES (?,?,?,0,10,2,'purti',1,0,?,0,?,0,?)",
        (pl, depot, daily_rate, reorder_point, on_hand, int(is_exception)),
    )


def test_rollup_inventory_surplus_non_moving_and_at_risk_bands_hand_worked(conn):
    """Pair A: desirable (max_cover=90d), rate 10/day, on_hand 1500 ->
    surplus_qty = 1500 - 90*10 = 600, surplus_value = 600*2.0 = 1200;
    zero issues in the 12mo window -> non_moving_value = on_hand*rate =
    1500*2.0 = 3000; not an exception -> non_moving wins over surplus,
    band='non_moving'.
    Pair B: essential (max_cover=120d), rate 5/day, on_hand 400 ->
    surplus_qty = max(0, 400-600) = 0 -> surplus_value 0; has issues ->
    band='healthy'.
    Pair C: is_exception=1 -> band='at_risk' regardless of its own
    surplus/non-moving numbers."""
    _seed_item(conn, "PL-A", "Brake gear", "desirable", 2.0)
    _seed_item(conn, "PL-B", "Brake gear", "essential", 3.0)
    _seed_item(conn, "PL-C", "Brake gear", "safety", 5.0)
    _seed_policy_row(conn, "PL-A", "WD-A", 10.0, 1500.0, 500.0, False)
    _seed_policy_row(conn, "PL-B", "WD-B", 5.0, 400.0, 300.0, False)
    _seed_policy_row(conn, "PL-C", "WD-C", 2.0, 100.0, 150.0, True)

    for month in MONTHS_2026:
        conn.execute(
            "INSERT INTO sanchay_demand_monthly (pl_number, depot_code, month, qty_raw, qty_cleaned) VALUES (?,?,?,0,0)",
            ("PL-A", "WD-A", month),
        )
    for month in MONTHS_2026[:4]:
        conn.execute(
            "INSERT INTO sanchay_demand_monthly (pl_number, depot_code, month, qty_raw, qty_cleaned) VALUES (?,?,?,20,20)",
            ("PL-B", "WD-B", month),
        )
    conn.commit()

    import datetime as dt
    n = rollup_inventory(conn, dt.date(2026, 12, 7), POLICY)
    assert n == 3

    rows = {r["pl_number"]: dict(r) for r in conn.execute("SELECT * FROM sanchay_an_inventory")}
    assert rows["PL-A"]["surplus_value"] == 1200.0
    assert rows["PL-A"]["non_moving_value"] == 3000.0
    assert rows["PL-A"]["band"] == "non_moving"
    assert rows["PL-B"]["surplus_value"] == 0.0
    assert rows["PL-B"]["band"] == "healthy"
    assert rows["PL-C"]["band"] == "at_risk"


def test_rollup_abc_ved_split_sums_to_100_percent_and_ved_mapping_hand_worked(conn):
    """5 items, trailing-12mo value: A=700, B=200, C=60, D=30, E=10
    (total 1000). Cumulative share: A 0.70 (<=0.70 -> A), A+B 0.90
    (<=0.90 -> B), A+B+C 0.96 (>0.90 -> C), rest also C (0.70/0.90 cuts
    from POLICY). VED: safety/vital -> V, essential -> E, desirable -> D."""
    _seed_item(conn, "PL-A", "Fam", "safety", 1.0)
    _seed_item(conn, "PL-B", "Fam", "vital", 1.0)
    _seed_item(conn, "PL-C", "Fam", "essential", 1.0)
    _seed_item(conn, "PL-D", "Fam", "desirable", 1.0)
    _seed_item(conn, "PL-E", "Fam", "desirable", 1.0)
    values = {"PL-A": 700.0, "PL-B": 200.0, "PL-C": 60.0, "PL-D": 30.0, "PL-E": 10.0}
    for pl, value in values.items():
        for month in MONTHS_2026:
            conn.execute(
                "INSERT INTO sanchay_demand_monthly (pl_number, depot_code, month, qty_raw, qty_cleaned) VALUES (?,?,?,?,?)",
                (pl, "WD-A", month, value / 12, value / 12),
            )
    conn.commit()

    import datetime as dt
    n = rollup_abc_ved(conn, dt.date(2026, 12, 7), POLICY)
    assert n == 5

    rows = {r["pl_number"]: dict(r) for r in conn.execute("SELECT * FROM sanchay_an_abc_ved")}
    assert rows["PL-A"]["abc_class"] == "A"
    assert rows["PL-B"]["abc_class"] == "B"
    assert rows["PL-C"]["abc_class"] == "C"
    assert rows["PL-D"]["abc_class"] == "C"
    assert rows["PL-A"]["ved_class"] == "V"
    assert rows["PL-B"]["ved_class"] == "V"
    assert rows["PL-C"]["ved_class"] == "E"
    assert rows["PL-D"]["ved_class"] == "D"
    total_share = sum(r["value_share"] for r in rows.values())
    assert total_share == pytest.approx(1.0)


def test_rollup_inventory_non_moving_edge_is_exactly_12_months_no_issues(conn):
    """11 of the 12 recent months have 0 issues and 1 has a real issue
    -> not non-moving (qty_12mo > 0). All 12 at 0 -> non-moving."""
    _seed_item(conn, "PL-A", "Fam", "desirable", 1.0)
    _seed_item(conn, "PL-B", "Fam", "desirable", 1.0)
    _seed_policy_row(conn, "PL-A", "WD-A", 1.0, 100.0, 50.0, False)
    _seed_policy_row(conn, "PL-B", "WD-A", 1.0, 100.0, 50.0, False)
    for month in MONTHS_2026:
        conn.execute("INSERT INTO sanchay_demand_monthly (pl_number, depot_code, month, qty_raw, qty_cleaned) VALUES ('PL-A','WD-A',?,0,0)", (month,))
    for month in MONTHS_2026[:11]:
        conn.execute("INSERT INTO sanchay_demand_monthly (pl_number, depot_code, month, qty_raw, qty_cleaned) VALUES ('PL-B','WD-A',?,0,0)", (month,))
    conn.execute("INSERT INTO sanchay_demand_monthly (pl_number, depot_code, month, qty_raw, qty_cleaned) VALUES ('PL-B','WD-A',?,5,5)", (MONTHS_2026[11],))
    conn.commit()

    import datetime as dt
    rollup_inventory(conn, dt.date(2026, 12, 7), POLICY)
    rows = {r["pl_number"]: dict(r) for r in conn.execute("SELECT * FROM sanchay_an_inventory")}
    assert rows["PL-A"]["band"] == "non_moving"
    assert rows["PL-B"]["band"] != "non_moving"


@pytest.mark.parametrize("days_late,expected_bucket", [(0, "current"), (1, "0-30"), (30, "0-30"), (31, "31-60"), (60, "31-60"), (61, "61-90"), (90, "61-90"), (91, "90+")])
def test_ageing_bucket_edges(days_late, expected_bucket):
    assert _ageing_bucket(days_late) == expected_bucket


def test_rollup_vendors_band_thresholds_hand_worked(conn):
    """Vendor Good: 2 orders delivered exactly on promised_on (delay 0
    each) -> avg_delay 0 <= 10 -> Good. Vendor Watch: delays [10, 12] ->
    avg 11, > 10 and <= 15 -> Watch. Vendor Poor: delays [16, 20] -> avg
    18 > 15 -> Poor."""
    conn.execute("INSERT INTO sanchay_vendors (name, vendor_group, families, state, mean_lead_time_days, lead_time_spread_days, late_share, unreliable) VALUES ('V-Good','VG1','Fam','MH',30,5,0.1,0)")
    conn.execute("INSERT INTO sanchay_vendors (name, vendor_group, families, state, mean_lead_time_days, lead_time_spread_days, late_share, unreliable) VALUES ('V-Watch','VG1','Fam','MH',30,5,0.1,0)")
    conn.execute("INSERT INTO sanchay_vendors (name, vendor_group, families, state, mean_lead_time_days, lead_time_spread_days, late_share, unreliable) VALUES ('V-Poor','VG1','Fam','MH',30,5,0.1,0)")
    _seed_item(conn, "PL-A", "Fam", "desirable", 1.0)

    orders = [
        ("PO-1", "V-Good", "2026-01-01", "2026-02-01", "2026-02-01"),
        ("PO-2", "V-Good", "2026-01-01", "2026-02-01", "2026-02-01"),
        ("PO-3", "V-Watch", "2026-01-01", "2026-02-01", "2026-02-11"),
        ("PO-4", "V-Watch", "2026-01-01", "2026-02-01", "2026-02-13"),
        ("PO-5", "V-Poor", "2026-01-01", "2026-02-01", "2026-02-17"),
        ("PO-6", "V-Poor", "2026-01-01", "2026-02-01", "2026-02-21"),
    ]
    for po, vendor, ordered_on, promised_on, received_on in orders:
        conn.execute(
            "INSERT INTO sanchay_orders (po_no, pl_number, depot_code, vendor_name, qty, ordered_on, promised_on, due_on, status) "
            "VALUES (?, 'PL-A', 'WD-A', ?, 10, ?, ?, ?, 'closed')",
            (po, vendor, ordered_on, promised_on, promised_on),
        )
        conn.execute("INSERT INTO sanchay_an_receipts (po_no, pl_number, depot_code, received_on, qty) VALUES (?, 'PL-A', 'WD-A', ?, 10)", (po, received_on))
    conn.commit()

    import datetime as dt
    rollup_vendors(conn, dt.date(2026, 12, 7), POLICY)
    rows = {r["vendor_name"]: dict(r) for r in conn.execute("SELECT * FROM sanchay_an_vendors")}
    assert rows["V-Good"]["avg_delay_days"] == 0.0
    assert rows["V-Good"]["band"] == "Good"
    assert rows["V-Watch"]["avg_delay_days"] == 11.0
    assert rows["V-Watch"]["band"] == "Watch"
    assert rows["V-Poor"]["avg_delay_days"] == 18.0
    assert rows["V-Poor"]["band"] == "Poor"
