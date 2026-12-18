from pathlib import Path

from wayam_sanchay.forecasters.seasonal_categories import category_row, load_item_categories

DATA_DIR = Path(__file__).parent.parent.parent / "data" / "sanchay"


def test_load_item_categories_reads_the_real_file():
    items = load_item_categories(DATA_DIR)
    assert items["3010 3038"] == {"family": "Brake gear", "criticality": "vital"}


def test_category_row_hand_worked():
    items = {"3010 3038": {"family": "Brake gear", "criticality": "vital"}}
    assert category_row("3010 3038", "WD-A", items) == ["Brake gear", "vital", "WD-A"]


def test_category_row_unknown_item_defaults_gracefully():
    assert category_row("nope", "WD-A", {}) == ["unknown", "unknown", "WD-A"]
