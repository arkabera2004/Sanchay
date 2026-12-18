"""Running the weekly pipeline twice must not pile up duplicates."""

from sanchay.db import get_session
from sanchay.models import Exception_, Proposal
from sanchay.orchestrator import run_weekly
from sanchay.seed import seed


def test_run_weekly_twice_does_not_duplicate_proposals_or_exceptions():
    seed()
    run_weekly()

    session = get_session()
    pending_after_first = session.query(Proposal).filter_by(status="pending").count()
    open_after_first = session.query(Exception_).filter_by(status="open").count()
    assert pending_after_first > 0
    assert open_after_first > 0

    run_weekly()

    pending_after_second = session.query(Proposal).filter_by(status="pending").count()
    open_after_second = session.query(Exception_).filter_by(status="open").count()
    superseded_after_second = session.query(Proposal).filter_by(status="superseded").count()

    # Same item-depot-type conditions recur on the second run, so the live
    # (pending/open) counts should land back where they were — not double —
    # with the first run's proposals demoted to "superseded" rather than
    # deleted or left duplicated alongside the new ones.
    assert pending_after_second == pending_after_first
    assert open_after_second == open_after_first
    assert superseded_after_second == pending_after_first
