"""Small shared read helpers used by the orchestrator, agents, and API."""

from __future__ import annotations

import datetime as dt

from sqlalchemy.orm import Session

from sanchay.models import StockPosition


def latest_stock_positions(session: Session) -> dict[tuple[int, int], float]:
    today = dt.date.today()
    positions = session.query(StockPosition).filter(StockPosition.date <= today).all()
    latest: dict[tuple[int, int], StockPosition] = {}
    for p in positions:
        key = (p.item_id, p.depot_id)
        if key not in latest or p.date > latest[key].date:
            latest[key] = p
    return {key: p.on_hand for key, p in latest.items()}
