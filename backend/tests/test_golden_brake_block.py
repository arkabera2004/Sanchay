"""Reproduces Section 3.5's worked example end to end through the real pipeline.

The brief's exact 900/4,200 split is illustrative, not an invariant of the
formulas — removing the tuning that used to force it (see docs/DECISIONS.md,
"golden-test tuning removed") means the demand leg no longer lands on 4,200
exactly. days_left and the transfer leg are robust (the seed's on_hand sits
squarely inside the bucket that rounds to each), so those stay exact
assertions; the demand leg and the forecast range use range assertions
instead of pinning a brittle exact number to a chain that includes a
statsforecast model fit.
"""

import datetime as dt

from sanchay.db import get_session
from sanchay.models import Depot, Exception_, Forecast, Item, Proposal
from sanchay.orchestrator import run_weekly
from sanchay.seed import seed


def test_golden_brake_block():
    seed()
    run_weekly()

    session = get_session()
    item = session.query(Item).filter_by(pl_number="PL-00231").one()
    golden_depot = session.query(Depot).filter_by(code="DPO-WAG-01").one()

    forecast = (
        session.query(Forecast)
        .filter_by(item_id=item.id, depot_id=golden_depot.id)
        .order_by(Forecast.id.desc())
        .first()
    )
    assert 1300 <= forecast.p50 <= 1650  # Section 3.5: "Forecast 1,450/month, range 1,300-1,650"

    exceptions = session.query(Exception_).filter_by(item_id=item.id, depot_id=golden_depot.id).all()
    assert len(exceptions) == 1
    assert exceptions[0].days_left == 38  # Section 3.5: "38 days of stock on hand"
    assert exceptions[0].priority == "critical"

    proposals = session.query(Proposal).filter_by(item_id=item.id, depot_id=golden_depot.id).all()
    by_type = {p.type: p for p in proposals}

    # Transfer rounds to the item's 100-unit lot size and lands exactly on the
    # brief's figure; it's a function of the source depot's own surplus, which
    # the seed data places squarely in the [850, 950) bucket.
    assert by_type["transfer"].qty == 900

    # Demand no longer lands on the brief's illustrative 4,200 once the
    # tuning is removed (it now comes out around 4,100 — see DECISIONS.md for
    # the derivation) — assert a range around the real formula's output
    # instead of a brittle exact pin.
    assert 3800 <= by_type["demand"].qty <= 4300

    assert by_type["transfer"].land_by <= dt.date.today() + dt.timedelta(days=38)
    assert by_type["demand"].land_by <= dt.date.today() + dt.timedelta(days=38)
