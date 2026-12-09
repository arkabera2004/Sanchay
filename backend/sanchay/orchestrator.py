"""Orchestrator: run_weekly() runs agents 01-06, run_daily() runs 05-06."""

from __future__ import annotations

import datetime as dt
import uuid

from sanchay.agents import a01_intake, a02_profiler, a03_forecaster, a04_policy, a05_cover, a06_recoupment
from sanchay.db import get_session
from sanchay.models import Issue, Item, Proposal
from sanchay.node import agent_run, current_run_id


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

        exceptions, days_left_by_key, surplus_by_key = _run_cover(session, forecasts, policies)
        _run_recoupment(session, exceptions, policies, forecasts, surplus_by_key, days_left_by_key)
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

        forecasts = {(f.item_id, f.depot_id): _forecast_result(f) for f in session.query(Forecast).all()}
        policies = {(p.item_id, p.depot_id): p for p in session.query(Policy).all()}

        exceptions, days_left_by_key, surplus_by_key = _run_cover(session, forecasts, policies)
        _run_recoupment(session, exceptions, policies, forecasts, surplus_by_key, days_left_by_key)
        return run_id
    finally:
        session.close()
        current_run_id.reset(token)


def _forecast_result(f) -> a03_forecaster.ForecastResult:
    return a03_forecaster.ForecastResult(
        key=(f.item_id, f.depot_id), model=f.model, p50=f.p50, p10=f.p10, p90=f.p90,
        backtest_error=f.backtest_error, confidence=f.confidence,
    )


def _run_cover(session, forecasts, policies):
    with agent_run("Agent 05", "daily"):
        return a05_cover.run(session, forecasts, policies)


def _run_recoupment(session, exceptions, policies, forecasts, surplus_by_key, days_left_by_key) -> list[Proposal]:
    on_hand_by_key = {(p.item_id, p.depot_id): v for (p, v) in _current_stock(session)}
    with agent_run("Agent 06", "daily"):
        return a06_recoupment.run(session, exceptions, policies, on_hand_by_key, surplus_by_key, days_left_by_key)


def _current_stock(session):
    from sanchay.models import StockPosition

    today = dt.date.today()
    positions = session.query(StockPosition).filter(StockPosition.date <= today).all()
    latest = {}
    for p in positions:
        key = (p.item_id, p.depot_id)
        if key not in latest or p.date > latest[key].date:
            latest[key] = p
    return [(p, p.on_hand) for p in latest.values()]
