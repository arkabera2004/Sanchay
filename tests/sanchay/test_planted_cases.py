import csv
from pathlib import Path


def _read_csv(path: Path) -> list[dict]:
    with path.open() as f:
        return list(csv.DictReader(f))


def _index(rows, *keys):
    return {tuple(r[k] for k in keys): r for r in rows}


def test_hero_item_exists_with_exact_attributes(generated_data_dir):
    items = _index(_read_csv(generated_data_dir / "items.csv"), "pl_number")
    hero = items[("3010 2217",)]
    assert hero["description"] == "Composition brake block"
    assert hero["criticality"] == "safety"
    assert float(hero["unit_rate_rs"]) == 402.0


def test_hero_pair_has_exact_aac_and_pattern(generated_data_dir):
    pairs = _index(_read_csv(generated_data_dir / "item_depot.csv"), "pl_number", "depot_code")
    hero_pair = pairs[("3010 2217", "WD-A")]
    assert hero_pair["pattern"] == "Seasonal"
    assert hero_pair["aac_on_record"] == "14400"


def test_hero_on_hand_is_exactly_820(generated_data_dir):
    stock_today = _index(_read_csv(generated_data_dir / "imms_stock_today.csv"), "pl_number", "depot_code")
    assert stock_today[("3010 2217", "WD-A")]["on_hand"] == "820"


def test_hero_has_an_open_po_from_vendor_1042(generated_data_dir):
    orders = [
        o for o in _read_csv(generated_data_dir / "ireps_orders.csv")
        if o["pl_number"] == "3010 2217" and o["depot_code"] == "WD-A" and o["status"] == "open"
    ]
    assert len(orders) == 1
    order = orders[0]
    assert order["vendor_name"] == "Vendor 1042"
    assert float(order["qty"]) == 4000
    assert order["promised_on"] == "2026-12-18"
    assert order["due_on"] == "2027-01-12"


def test_donor_depot_d_holds_a_real_surplus_of_the_hero_item(generated_data_dir):
    stock_today = _index(_read_csv(generated_data_dir / "imms_stock_today.csv"), "pl_number", "depot_code")
    donor_on_hand = float(stock_today[("3010 2217", "WD-D")]["on_hand"])
    hero_on_hand = float(stock_today[("3010 2217", "WD-A")]["on_hand"])
    assert donor_on_hand > hero_on_hand * 3


def test_named_items_exist_at_their_named_depots(generated_data_dir):
    pairs = _index(_read_csv(generated_data_dir / "item_depot.csv"), "pl_number", "depot_code")
    for pl, depot in [
        ("3010 2308", "WD-C"), ("3020 4411", "WD-A"), ("3040 1120", "WD-F"), ("3050 0932", "WD-B"),
        ("3060 7715", "WD-H"), ("3060 7702", "WD-H"), ("3070 2044", "WD-E"), ("3080 5513", "WD-G"),
        ("3090 8821", "WD-J"),
    ]:
        assert (pl, depot) in pairs, f"{pl} missing at {depot}"


def test_pattern_mix_is_still_close_to_exact_after_planting(generated_data_dir):
    """Planting prefers a same-pattern donor pair to move, but an item's own
    pairs aren't guaranteed to include one of every pattern — a handful of
    pairs can drift category. Checked within a small band, not bit-exact;
    see DECISIONS.md."""
    from collections import Counter

    pairs = _read_csv(generated_data_dir / "item_depot.csv")
    counts = Counter(p["pattern"] for p in pairs)
    target = {"Steady": 1420, "Seasonal": 760, "Lumpy": 540, "New": 120}
    for pattern, expected in target.items():
        assert abs(counts[pattern] - expected) <= 5, f"{pattern}: {counts[pattern]} vs {expected}"


def test_new_item_has_an_analog_at_the_same_depot(generated_data_dir):
    pairs = _index(_read_csv(generated_data_dir / "item_depot.csv"), "pl_number", "depot_code")
    assert pairs[("3060 7715", "WD-H")]["pattern"] == "New"
    assert pairs[("3060 7702", "WD-H")]["pattern"] == "Steady"
