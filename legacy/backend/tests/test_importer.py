"""Round 4 R10: CSV importer, exercised against tests/fixtures/import_sample/
(copied to a scratch tmp_path so import_directory's writes — notably
import_report.json — never touch the committed fixture).

Imports once per test session (module-scoped fixture): import is insert-only,
so calling it more than once against the shared test DB would re-insert the
same natural keys and hit unique constraints.
"""

import shutil
from pathlib import Path

import pytest

from sanchay.db import Base, engine, get_session
from sanchay.importer import import_directory
from sanchay.models import Depot, Item, PurchaseOrder, StockPosition

FIXTURE_DIR = Path(__file__).parent / "fixtures" / "import_sample"


@pytest.fixture(scope="module")
def imported(tmp_path_factory):
    # Reset the test DB first: import is insert-only, so re-running this file
    # against the persistent test-sanchay.db (e.g. in a second pytest
    # invocation) would re-insert the same natural keys and hit unique
    # constraints.
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    data_dir = tmp_path_factory.mktemp("import_sample")
    shutil.copytree(FIXTURE_DIR, data_dir, dirs_exist_ok=True)
    report = import_directory(str(data_dir))
    return data_dir, report


def test_import_loads_valid_rows_and_rejects_invalid_ones(imported):
    _data_dir, report = imported

    # items.csv: 2 valid, 2 rejected (bad PL format, bad criticality)
    assert report["rows_ok"]["items"] == 2
    assert report["rows_rejected"]["items"] == 2

    # depots.csv: 1 valid, 1 rejected (missing code)
    assert report["rows_ok"]["depots"] == 1
    assert report["rows_rejected"]["depots"] == 1

    assert report["rows_ok"]["vendors"] == 1

    # stock_positions.csv: 1 valid, 2 rejected (unknown depot, unknown item)
    assert report["rows_ok"]["stock_positions"] == 1
    assert report["rows_rejected"]["stock_positions"] == 2

    # purchase_orders.csv: 1 valid, 1 rejected (unknown vendor)
    assert report["rows_ok"]["purchase_orders"] == 1
    assert report["rows_rejected"]["purchase_orders"] == 1

    assert report["imported_at"]
    reasons = {r["reason"] for r in report["rejections"]}
    assert any("pl_number" in r for r in reasons)
    assert any("criticality" in r for r in reasons)
    assert any("depot_code" in r for r in reasons)
    assert any("vendor_name" in r for r in reasons)


def test_import_writes_report_to_the_data_dir(imported):
    data_dir, _report = imported
    assert (data_dir / "import_report.json").exists()


def test_import_actually_loads_rows_into_the_database(imported):
    _data_dir, _report = imported

    session = get_session()
    items = session.query(Item).filter(Item.pl_number.like("PL-0000%")).all()
    assert {i.pl_number for i in items} == {"PL-00001", "PL-00002"}

    depot = session.query(Depot).filter_by(code="DPO-TEST-01").one()
    assert depot.name == "Test Depot 1"

    stock = session.query(StockPosition).filter_by(depot_id=depot.id).all()
    assert len(stock) == 1
    assert stock[0].on_hand == 1837

    pos = session.query(PurchaseOrder).filter_by(depot_id=depot.id).all()
    assert len(pos) == 1
    assert pos[0].po_no == "PO-TEST-001"
