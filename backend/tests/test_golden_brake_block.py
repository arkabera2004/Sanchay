"""Reproduces Section 3.5's worked example end to end through the real pipeline."""

import datetime as dt

from sanchay.db import get_session
from sanchay.models import Depot, Exception_, Item, Proposal
from sanchay.orchestrator import run_weekly
from sanchay.seed import seed


def test_golden_brake_block():
    seed()
    run_weekly()

    session = get_session()
    item = session.query(Item).filter_by(pl_number="PL-00231").one()
    golden_depot = session.query(Depot).filter_by(code="DPO-WAG-01").one()

    exceptions = session.query(Exception_).filter_by(item_id=item.id, depot_id=golden_depot.id).all()
    assert len(exceptions) == 1
    assert exceptions[0].days_left == 38
    assert exceptions[0].priority == "critical"

    proposals = session.query(Proposal).filter_by(item_id=item.id, depot_id=golden_depot.id).all()
    by_type = {p.type: p for p in proposals}
    assert by_type["transfer"].qty == 900
    assert by_type["demand"].qty == 4200
    assert by_type["transfer"].land_by <= dt.date.today() + dt.timedelta(days=38)
    assert by_type["demand"].land_by <= dt.date.today() + dt.timedelta(days=38)
