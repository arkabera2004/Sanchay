from sanchay.agents.a02_profiler import (
    _classify_one,
    annual_issue_values,
    classify_abc,
    coverage_months_for_abc,
)
from sanchay.models import Item


def test_classify_steady():
    values = [100.0] * 36
    assert _classify_one(values) == "steady"


def test_classify_lumpy_on_high_cv():
    values = [0, 0, 0, 500, 0, 0, 0, 400, 0, 0, 0, 600] * 3
    assert _classify_one(values) == "lumpy"


def test_classify_new_on_short_history():
    assert _classify_one([10.0, 20.0, 15.0]) == "new"


def test_classify_seasonal_on_repeating_swing():
    base = [100.0] * 12
    seasonal = base.copy()
    for m in (5, 6, 7):
        seasonal[m] = 150.0
    values = seasonal * 3
    assert _classify_one(values) == "seasonal"


def _item(item_id: int, price: float) -> Item:
    return Item(id=item_id, pl_number=f"PL-{item_id:08d}", description="x", category="x", criticality="essential", unit="nos", lot_size=1, unit_price=price)


def test_annual_issue_values_uses_last_12_months_and_unit_price():
    items_by_id = {1: _item(1, price=10.0)}
    series_by_pair = {(1, 1): [0.0] * 24 + [100.0] * 12}  # only the last 12 months count
    values = annual_issue_values(series_by_pair, items_by_id)
    assert values[(1, 1)] == 10.0 * 1200


def test_classify_abc_splits_by_cumulative_value_share():
    # One dominant item (70% of value), several small ones making up the rest.
    annual_values = {
        ("item", "A"): 700.0,
        ("item", "B"): 150.0,
        ("item", "C1"): 100.0,
        ("item", "C2"): 25.0,
        ("item", "C3"): 25.0,
    }
    classes = classify_abc(annual_values)
    assert classes[("item", "A")] == "A"
    assert classes[("item", "B")] == "B"
    assert classes[("item", "C1")] == "C"


def test_classify_abc_zero_value_is_d():
    classes = classify_abc({("item", "dead"): 0.0, ("item", "live"): 100.0})
    assert classes[("item", "dead")] == "D"
    assert classes[("item", "live")] == "A"


def test_coverage_months_for_abc_matches_rule_book():
    from sanchay.rules import get_rule

    assert coverage_months_for_abc("A") == get_rule("coverage_A").value
    assert coverage_months_for_abc("B") == get_rule("coverage_B").value
    assert coverage_months_for_abc("D") == get_rule("coverage_C").value  # D falls back to C
