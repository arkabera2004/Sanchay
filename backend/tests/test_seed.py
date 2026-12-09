from sanchay.db import get_session
from sanchay.models import Depot, Item, StockPosition
from sanchay.seed import seed


def test_seed_creates_golden_brake_block():
    seed()
    session = get_session()
    item = session.query(Item).filter_by(pl_number="PL-00231").one()
    assert item.description == "Composition brake block"
    assert item.criticality == "vital"

    golden_depot = session.query(Depot).filter_by(code="DPO-WAG-01").one()
    source_depot = session.query(Depot).filter_by(code="DPO-WAG-02").one()

    on_hand_golden = session.query(StockPosition).filter_by(item_id=item.id, depot_id=golden_depot.id).one().on_hand
    on_hand_source = session.query(StockPosition).filter_by(item_id=item.id, depot_id=source_depot.id).one().on_hand

    assert on_hand_golden == 1837
    assert on_hand_source == 1929


def test_seed_creates_broad_catalog():
    seed()
    session = get_session()
    count = session.query(Item).count()
    assert count == 60
