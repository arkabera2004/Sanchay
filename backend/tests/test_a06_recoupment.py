import datetime as dt

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from sanchay.agents.a03_forecaster import ForecastResult
from sanchay.agents.a05_cover import dues_pipeline
from sanchay.agents.a06_recoupment import _round_qty, compute_npq, find_transfer_sources, net_requirements
from sanchay.db import Base
from sanchay.models import Depot, Exception_, Item, Policy, PurchaseOrder, Vendor
from sanchay.node import current_run_id
from sanchay.rules import get_rule


def _policy(**overrides) -> Policy:
    defaults = dict(
        item_id=1, depot_id=1, service_level=0.95, safety_stock=100.0, reorder_point=0.0,
        max_qty=0.0, proposed_aac=0.0, lead_time_mean_days=45.0,
    )
    defaults.update(overrides)
    return Policy(**defaults)


def _forecast(p50: float = 1000.0, model: str = "AutoETS") -> ForecastResult:
    return ForecastResult(key=(1, 1), model=model, p50=p50, p10=p50 * 0.8, p90=p50 * 1.2, backtest_error=0.2, confidence="normal")


def make_session():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine)()


def test_round_qty_defaults_to_whole_units():
    assert _round_qty(917.6) == 918
    assert _round_qty(4187.2) == 4187


def test_round_qty_uses_item_lot_size():
    assert _round_qty(917.6, lot_size=100) == 900
    assert _round_qty(4187.98, lot_size=100) == 4200
    assert _round_qty(49, lot_size=100) == 0
    assert _round_qty(51, lot_size=100) == 100


def test_round_qty_lot_size_below_one_is_treated_as_one():
    assert _round_qty(5.4, lot_size=0) == 5


def test_find_transfer_sources_picks_same_item_different_depot():
    net_req = {(1, 1): 5000.0}
    surplus = {(1, 2): 900.0, (2, 2): 5000.0}  # item 2's surplus must not leak into item 1's need

    token = current_run_id.set("test")
    try:
        sources = find_transfer_sources(net_req, surplus)
    finally:
        current_run_id.reset(token)

    assert sources[(1, 1)] == ((1, 2), 900.0)


def test_net_requirement_subtracts_pending_po_dues():
    """Net requirement = forecast need (max_qty) less stock less dues (Section 3.2, Agent 06)."""
    session = make_session()
    item = Item(pl_number="PL-1", description="x", category="c", criticality="vital")
    depot = Depot(code="A", name="A", zone="Z")
    vendor = Vendor(name="V")
    session.add_all([item, depot, vendor])
    session.commit()

    today = dt.date.today()
    session.add(
        PurchaseOrder(
            po_no="PO-1", item_id=item.id, depot_id=depot.id, vendor_id=vendor.id,
            qty=500, due_date=today + dt.timedelta(days=10), status="open",
        )
    )
    session.commit()

    key = (item.id, depot.id)
    policy = Policy(item_id=item.id, depot_id=depot.id, service_level=0.98, safety_stock=0, reorder_point=0, max_qty=5000, proposed_aac=0)
    exception = Exception_(item_id=item.id, depot_id=depot.id, days_left=20, reason="test", priority="critical", status="open")

    token = current_run_id.set("test")
    try:
        # The PO lands in 10 days, well within the 30-day horizon estimated from on_hand alone.
        dues = dues_pipeline(session, days_left_estimate={key: 30})
        net = net_requirements([exception], {key: policy}, {key: 1000.0}, dues)
    finally:
        current_run_id.reset(token)

    assert dues[key] == 500
    # max_qty(5000) - on_hand(1000) - dues(500) = 3500, not 4000.
    assert net[key] == 3500


def test_net_requirement_ignores_dues_outside_the_cover_horizon():
    session = make_session()
    item = Item(pl_number="PL-1", description="x", category="c", criticality="vital")
    depot = Depot(code="A", name="A", zone="Z")
    vendor = Vendor(name="V")
    session.add_all([item, depot, vendor])
    session.commit()

    today = dt.date.today()
    session.add(
        PurchaseOrder(
            po_no="PO-1", item_id=item.id, depot_id=depot.id, vendor_id=vendor.id,
            qty=500, due_date=today + dt.timedelta(days=60), status="open",
        )
    )
    session.commit()

    key = (item.id, depot.id)
    policy = Policy(item_id=item.id, depot_id=depot.id, service_level=0.98, safety_stock=0, reorder_point=0, max_qty=5000, proposed_aac=0)
    exception = Exception_(item_id=item.id, depot_id=depot.id, days_left=20, reason="test", priority="critical", status="open")

    token = current_run_id.set("test")
    try:
        # The PO lands in 60 days, past the 30-day cover horizon, so it shouldn't count.
        dues = dues_pipeline(session, days_left_estimate={key: 30})
        net = net_requirements([exception], {key: policy}, {key: 1000.0}, dues)
    finally:
        current_run_id.reset(token)

    assert key not in dues
    assert net[key] == 4000


def test_compute_npq_basic_requirement():
    policy = _policy()
    forecast = _forecast(p50=900.0)  # 30/day
    npq, rule_ids, breakdown = compute_npq(
        forecast=forecast, policy=policy, on_hand=500.0, dues=0.0,
        abc_class="C", criticality="essential", max_annual_consumption=0.0,
    )
    # requirement = (lead_time 45 + coverage_C 12mo*30=360) days * 30/day = 12150
    # + safety_stock 100 - on_hand 500 - dues 0
    assert npq == pytest.approx(12150 + 100 - 500)
    assert "coverage_C" in rule_ids
    assert "udm_stock_counted" in rule_ids
    assert breakdown["requirement"] == pytest.approx(12150)
    assert breakdown["on_hand"] == 500.0
    assert breakdown["final_npq"] == pytest.approx(npq)
    assert breakdown["cap_value"] is None


def test_compute_npq_never_negative():
    policy = _policy(safety_stock=0.0)
    forecast = _forecast(p50=30.0)
    npq, _, _breakdown = compute_npq(
        forecast=forecast, policy=policy, on_hand=1_000_000.0, dues=0.0,
        abc_class="A", criticality="essential", max_annual_consumption=0.0,
    )
    assert npq == 0.0


def test_compute_npq_capped_for_established_ab_item():
    policy = _policy(safety_stock=0.0, lead_time_mean_days=0.0)
    forecast = _forecast(p50=100000.0)  # deliberately huge, to force the cap to bind
    npq, rule_ids, _breakdown = compute_npq(
        forecast=forecast, policy=policy, on_hand=0.0, dues=0.0,
        abc_class="A", criticality="essential", max_annual_consumption=1000.0,
    )
    cap = 1000.0 * get_rule("npq_cap_AB").value
    assert npq == pytest.approx(cap)
    assert "npq_cap_AB" in rule_ids


def test_compute_npq_capped_higher_for_c_item():
    policy = _policy(safety_stock=0.0, lead_time_mean_days=0.0)
    forecast = _forecast(p50=100000.0)
    npq, rule_ids, _breakdown = compute_npq(
        forecast=forecast, policy=policy, on_hand=0.0, dues=0.0,
        abc_class="C", criticality="essential", max_annual_consumption=1000.0,
    )
    cap = 1000.0 * get_rule("npq_cap_C").value
    assert npq == pytest.approx(cap)
    assert "npq_cap_C" in rule_ids
    assert get_rule("npq_cap_C").value > get_rule("npq_cap_AB").value


def test_compute_npq_new_item_capped_at_first_buy_months():
    policy = _policy(safety_stock=0.0, lead_time_mean_days=0.0)
    forecast = _forecast(p50=100000.0, model="analog")  # "analog" == new/insufficient-history item
    npq, rule_ids, _breakdown = compute_npq(
        forecast=forecast, policy=policy, on_hand=0.0, dues=0.0,
        abc_class="C", criticality="essential", max_annual_consumption=0.0,
    )
    daily_rate = 100000.0 / 30
    expected_cap = get_rule("new_item_first_buy").value * 30 * daily_rate
    assert npq == pytest.approx(expected_cap)
    assert "new_item_first_buy" in rule_ids


def test_compute_npq_new_safety_item_gets_a_full_year_cap():
    policy = _policy(safety_stock=0.0, lead_time_mean_days=0.0)
    forecast = _forecast(p50=100000.0, model="analog")
    npq, _, _breakdown = compute_npq(
        forecast=forecast, policy=policy, on_hand=0.0, dues=0.0,
        abc_class="C", criticality="vital", max_annual_consumption=0.0,
    )
    daily_rate = 100000.0 / 30
    assert npq == pytest.approx(360 * daily_rate)
