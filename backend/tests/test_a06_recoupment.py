import datetime as dt

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from sanchay.agents.a05_cover import dues_pipeline
from sanchay.agents.a06_recoupment import _round_qty, find_transfer_sources, net_requirements
from sanchay.db import Base
from sanchay.models import Depot, Exception_, Item, Policy, PurchaseOrder, Vendor
from sanchay.node import current_run_id


def make_session():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine)()


def test_round_qty_rounds_to_nearest_100():
    assert _round_qty(917.6) == 900
    assert _round_qty(4187.98) == 4200
    assert _round_qty(49) == 0
    assert _round_qty(51) == 100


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
