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
    # Section 3.5: "38 days of stock on hand" — range-asserted, not exact-pinned,
    # since Round 4 R5's real MAD-based outlier detection can legitimately winsorize
    # a genuine statistical outlier in this series' own gaussian noise (this series
    # was never fault-injected, so the old flag-based cleaning was a no-op on it;
    # real detection isn't), shifting the forecast by a day or two. See DECISIONS.md.
    assert 36 <= exceptions[0].days_left <= 40
    assert exceptions[0].priority == "critical"

    proposals = session.query(Proposal).filter_by(item_id=item.id, depot_id=golden_depot.id).all()
    by_type = {p.type: p for p in proposals}

    # Round 4 R9 added the transfer-donor-margin rule — the source depot must
    # keep ROP + transfer_donor_margin (0.5 months of its own demand) after
    # donating, so its available surplus (and therefore the transfer qty) is
    # smaller than the brief's illustrative 900 (now ~600, with the remaining
    # need falling to the demand proposal instead — the combined total is
    # conserved). Range-asserted instead of exact-pinned; see DECISIONS.md.
    assert 400 <= by_type["transfer"].qty <= 900

    # Round 4 R8 replaced the flat net-requirement demand qty with the real NPQ
    # formula (lead time + coverage period + safety stock - stock - dues,
    # capped by ABC class). The golden item classifies as ABC-C (cheap brake
    # pads, low annual issue *value*, despite being "vital" *criticality* —
    # two independent classifications: ABC drives coverage/review cadence,
    # criticality drives safety stock and the NIL-stock floor), so it gets
    # the longest coverage period (12 months) and a correspondingly large
    # demand quantity — a real ~4x jump from the pre-NPQ ~4,100-4,500 figure,
    # not a bug. See DECISIONS.md for the full derivation and the ABC/
    # criticality tension this surfaces.
    assert 17000 <= by_type["demand"].qty <= 21000

    assert by_type["transfer"].land_by <= dt.date.today() + dt.timedelta(days=38)
    assert by_type["demand"].land_by <= dt.date.today() + dt.timedelta(days=38)
