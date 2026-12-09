import datetime as dt

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from sanchay.agents import a01_intake
from sanchay.db import Base
from sanchay.models import Depot, Item, StockPosition
from sanchay.node import current_run_id


def make_session():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine)()


def test_item_depot_model_matches_distinct_stock_positions():
    session = make_session()
    item = Item(pl_number="PL-1", description="x", category="c", criticality="vital")
    depot_a = Depot(code="A", name="A", zone="Z")
    depot_b = Depot(code="B", name="B", zone="Z")
    session.add_all([item, depot_a, depot_b])
    session.commit()
    session.add_all(
        [
            StockPosition(item_id=item.id, depot_id=depot_a.id, date=dt.date.today(), on_hand=10),
            StockPosition(item_id=item.id, depot_id=depot_b.id, date=dt.date.today(), on_hand=20),
        ]
    )
    session.commit()

    token = current_run_id.set("test")
    try:
        pairs = a01_intake.run(session, trigger="weekly")
    finally:
        current_run_id.reset(token)

    keys = {(p.item_id, p.depot_id) for p in pairs}
    assert keys == {(item.id, depot_a.id), (item.id, depot_b.id)}
