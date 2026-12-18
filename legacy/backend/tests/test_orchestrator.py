"""Every agent_runs row for a given run_id must carry that run's actual trigger."""

from sanchay.db import get_session
from sanchay.models import AgentRun
from sanchay.orchestrator import run_daily, run_weekly
from sanchay.seed import seed


def test_run_weekly_labels_all_agents_weekly():
    seed()
    run_id = run_weekly()

    session = get_session()
    agents = session.query(AgentRun).filter_by(run_id=run_id).all()
    assert len(agents) == 6
    assert all(a.trigger == "weekly" for a in agents)


def test_run_daily_labels_all_agents_daily():
    seed()
    run_weekly()  # daily needs forecasts/policies already on record
    run_id = run_daily()

    session = get_session()
    agents = session.query(AgentRun).filter_by(run_id=run_id).all()
    assert len(agents) == 2  # only Agent 05 and Agent 06 run daily
    assert all(a.trigger == "daily" for a in agents)
