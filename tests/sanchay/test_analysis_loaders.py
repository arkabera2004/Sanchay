from pathlib import Path

import pytest
from wayam_sanchay.analysis import DataIntakeError, check_freshness, read_mapped_csv, store_reference_tables
from wayam_sanchay.store import DB_PATH, get_connection, reset_schema

DATA_DIR = Path(__file__).parent.parent.parent / "data" / "sanchay"


def setup_function():
    if DB_PATH.exists():
        DB_PATH.unlink()


def test_read_mapped_csv_missing_file_raises():
    with pytest.raises(DataIntakeError):
        read_mapped_csv(DATA_DIR / "does_not_exist.csv", {"a": "a"})


def test_store_reference_tables_loads_everything():
    reset_schema()
    counts = store_reference_tables(DATA_DIR)
    assert counts["depots"] == 12
    assert counts["vendors"] == 180
    assert counts["items"] == 260
    assert counts["item_depot"] == 2840

    conn = get_connection()
    row_count = conn.execute("SELECT COUNT(*) AS n FROM sanchay_items").fetchone()["n"]
    conn.close()
    assert row_count == 260


def test_check_freshness_passes_for_the_main_dataset():
    check_freshness(DATA_DIR, as_of=__import__("datetime").date(2026, 12, 7))


def test_check_freshness_fails_for_udm_f_empty_variant():
    with pytest.raises(DataIntakeError, match="zero rows"):
        check_freshness(DATA_DIR / "variants" / "udm_f_empty", as_of=__import__("datetime").date(2026, 12, 7))


def test_check_freshness_fails_for_imms_stale_variant():
    with pytest.raises(DataIntakeError, match="old"):
        check_freshness(DATA_DIR / "variants" / "imms_stale", as_of=__import__("datetime").date(2026, 12, 7))


def test_check_freshness_fails_for_empty_first_use_variant():
    with pytest.raises(DataIntakeError, match="ever"):
        check_freshness(DATA_DIR / "variants" / "empty_first_use", as_of=__import__("datetime").date(2026, 12, 7))
