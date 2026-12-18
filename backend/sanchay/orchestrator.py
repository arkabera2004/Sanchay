"""Orchestrator: run_weekly() runs agents 01-06, run_daily() runs 05-06."""

from __future__ import annotations

import uuid

from sanchay.agents import a01_intake, a02_profiler, a03_forecaster, a04_policy, a05_cover, a06_recoupment
from sanchay.db import get_session
from sanchay.models import Issue, Item, Proposal
from sanchay.node import agent_run, current_run_id
from sanchay.queries import latest_stock_positions


def run_weekly() -> str:
    run_id = str(uuid.uuid4())
    token = current_run_id.set(run_id)
    session = get_session()
    try:
        with agent_run("Agent 01", "weekly"):
            pairs = a01_intake.run(session, trigger="weekly")

        all_issues = session.query(Issue).all()
        items_by_id = {item.id: item for item in session.query(Item).all()}
        all_months = sorted({i.date for i in all_issues})

        with agent_run("Agent 02", "weekly"):
            series_by_pair = a02_profiler.run(session, pairs, all_issues)

        with agent_run("Agent 03", "weekly"):
            forecasts = a03_forecaster.run(session, series_by_pair, items_by_id, all_months)

        with agent_run("Agent 04", "weekly"):
            policies = a04_policy.run(session, forecasts, items_by_id)

        exceptions, days_left_by_key, surplus_by_key, dues_by_key = _run_cover(session, forecasts, policies, "weekly")
        _run_recoupment(session, exceptions, policies, forecasts, surplus_by_key, days_left_by_key, dues_by_key, "weekly")
        return run_id
    finally:
        session.close()
        current_run_id.reset(token)


def run_daily() -> str:
    run_id = str(uuid.uuid4())
    token = current_run_id.set(run_id)
    session = get_session()
    try:
        from sanchay.models import Forecast, Policy

        # Round 4 R7: 12 rows now exist per item-depot — keep only the nearest
        # upcoming month per key (.asc() + first-seen-wins), not whichever the
        # unordered query happens to return last.
        forecasts: dict[tuple[int, int], object] = {}
        for f in session.query(Forecast).order_by(Forecast.month.asc()).all():
            key = (f.item_id, f.depot_id)
            if key not in forecasts:
                forecasts[key] = _forecast_result(f)
        policies = {(p.item_id, p.depot_id): p for p in session.query(Policy).all()}

        exceptions, days_left_by_key, surplus_by_key, dues_by_key = _run_cover(session, forecasts, policies, "daily")
        _run_recoupment(session, exceptions, policies, forecasts, surplus_by_key, days_left_by_key, dues_by_key, "daily")
        return run_id
    finally:
        session.close()
        current_run_id.reset(token)


def _forecast_result(f) -> a03_forecaster.ForecastResult:
    return a03_forecaster.ForecastResult(
        key=(f.item_id, f.depot_id), model=f.model, p50=f.p50, p10=f.p10, p90=f.p90,
        backtest_error=f.backtest_error, confidence=f.confidence,
    )


def _run_cover(session, forecasts, policies, trigger: str):
    with agent_run("Agent 05", trigger):
        return a05_cover.run(session, forecasts, policies)


def _run_recoupment(session, exceptions, policies, forecasts, surplus_by_key, days_left_by_key, dues_by_key, trigger: str) -> list[Proposal]:
    on_hand_by_key = latest_stock_positions(session)
    with agent_run("Agent 06", trigger):
        return a06_recoupment.run(session, exceptions, policies, on_hand_by_key, surplus_by_key, days_left_by_key, dues_by_key, forecasts)
