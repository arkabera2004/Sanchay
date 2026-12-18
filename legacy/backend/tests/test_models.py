import datetime as dt

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from sanchay.db import Base
from sanchay.models import Depot, Issue, Item


def make_session():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine)()


def test_item_and_depot_roundtrip():
    session = make_session()
    item = Item(pl_number="PL-00231", description="Composition brake block", category="Brake gear", criticality="vital")
    depot = Depot(code="DPO-WAG-01", name="Wagon Depot 1", zone="Central")
    session.add_all([item, depot])
    session.commit()

    assert session.query(Item).filter_by(pl_number="PL-00231").one().description == "Composition brake block"
    assert session.query(Depot).filter_by(code="DPO-WAG-01").one().zone == "Central"


def test_issue_links_to_item_and_depot():
    session = make_session()
    item = Item(pl_number="PL-00001", description="Test item", category="Misc", criticality="desirable")
    depot = Depot(code="DPO-01", name="Depot 1", zone="North")
    session.add_all([item, depot])
    session.commit()

    issue = Issue(item_id=item.id, depot_id=depot.id, date=dt.date.today(), qty=10)
    session.add(issue)
    session.commit()

    fetched = session.query(Issue).one()
    assert fetched.item.pl_number == "PL-00001"
    assert fetched.depot.code == "DPO-01"
