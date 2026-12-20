from wayam_sanchay.planner import (
    build_options,
    build_reasons,
    days_without_stock,
    estimate_cost_now,
    estimate_transfer_cost,
    estimate_wagons_held_up,
)


def test_estimate_cost_now_hand_worked():
    assert estimate_cost_now(qty=100.0, unit_rate_rs=50.0) == 5000.0


def test_estimate_wagons_held_up_hand_worked():
    """net_need=250, pack_size=100 -> ceil(250/100) = 3."""
    assert estimate_wagons_held_up(net_need=250.0, pack_size=100) == 3


def test_estimate_wagons_held_up_is_zero_for_no_shortage():
    assert estimate_wagons_held_up(net_need=0.0, pack_size=100) == 0


def test_estimate_wagons_held_up_floors_at_one_for_any_real_shortage():
    assert estimate_wagons_held_up(net_need=1.0, pack_size=1000) == 1


def test_days_without_stock_hand_worked():
    """cover=10, L=20, sd_L=5 -> low = 20-5-10=5, high = 20+5-10=15."""
    low, high = days_without_stock(cover=10.0, lead_time_days=20.0, sd_lead_time_days=5.0)
    assert low == 5.0
    assert high == 15.0


def test_days_without_stock_floors_at_zero_when_cover_exceeds_lead_time():
    low, high = days_without_stock(cover=100.0, lead_time_days=20.0, sd_lead_time_days=5.0)
    assert low == 0.0
    assert high == 0.0


def test_build_options_includes_transfer_when_transfer_qty_is_positive():
    options = build_options(transfer_qty=50.0, demand_qty=100.0, unit_rate_rs=10.0, pack_size=25, cover=5.0, lead_time_days=20.0, sd_lead_time_days=5.0)
    labels = [o.label for o in options]
    assert labels == ["transfer + demand", "demand only", "wait for the late order"]


def test_build_options_omits_transfer_when_no_surplus_exists():
    options = build_options(transfer_qty=0.0, demand_qty=100.0, unit_rate_rs=10.0, pack_size=25, cover=5.0, lead_time_days=20.0, sd_lead_time_days=5.0)
    labels = [o.label for o in options]
    assert labels == ["demand only", "wait for the late order"]


def test_build_options_recommends_exactly_one():
    options = build_options(transfer_qty=50.0, demand_qty=100.0, unit_rate_rs=10.0, pack_size=25, cover=5.0, lead_time_days=20.0, sd_lead_time_days=5.0)
    assert sum(o.recommended for o in options) == 1


def test_build_options_transfer_plus_demand_costs_less_than_demand_only():
    """Transferring 50 of a 100 need should cost less than buying all 100."""
    options = build_options(transfer_qty=50.0, demand_qty=100.0, unit_rate_rs=10.0, pack_size=25, cover=5.0, lead_time_days=20.0, sd_lead_time_days=5.0)
    by_label = {o.label: o for o in options}
    assert by_label["transfer + demand"].cost_now < by_label["demand only"].cost_now


def test_build_reasons_has_every_required_source():
    reasons = build_reasons("PL1", "D", on_hand=100.0, daily_rate_value=5.0, lead_time_days=20.0, lead_time_source="purti", dues_on_time_value=30.0)
    sources = {r["source"] for r in reasons}
    assert sources == {"iMMS", "UDM", "Purti", "IREPS"}
    assert all("record_ref" in r and "text" in r for r in reasons)


def test_build_reasons_labels_the_fallback_lead_time_source():
    reasons = build_reasons("PL1", "D", on_hand=100.0, daily_rate_value=5.0, lead_time_days=45.0, lead_time_source="fallback", dues_on_time_value=0.0)
    purti_reason = next(r for r in reasons if r["source"].startswith("Purti"))
    assert purti_reason["source"] == "Purti (fallback)"


def test_estimate_transfer_cost_hand_worked():
    """500 units at Rs 402 (the hero's own unit rate), 5% logistics
    share: 500*402*0.05 = 10,050."""
    assert estimate_transfer_cost(transfer_qty=500.0, unit_rate_rs=402.0) == 10050.0


def test_build_options_hero_hand_worked_costs():
    """Hero item: unit_rate_rs=402, pack_size=25. transfer_qty=500,
    demand_qty=1000 (the full net_need, not reduced by the transfer):
    - "transfer + demand": remaining = 1000-500=500 -> cost =
      transfer cost (500*402*0.05=10,050) + demand cost (500*402=
      201,000) = 211,050.
    - "demand only": the FULL 1000 units -> cost = 1000*402=402,000,
      strictly greater than 0 and greater than the blended option."""
    options = build_options(
        transfer_qty=500.0, demand_qty=1000.0, unit_rate_rs=402.0, pack_size=25,
        cover=10.0, lead_time_days=80.0, sd_lead_time_days=10.0,
    )
    by_label = {o.label: o for o in options}
    assert by_label["transfer + demand"].cost_now == 211050.0
    assert by_label["demand only"].cost_now == 402000.0
    assert by_label["demand only"].cost_now > 0


def test_build_options_uses_open_po_arrival_when_sooner_than_a_fresh_order():
    """cover=5, a fresh order would take lead_time_days=93, but an
    open PO is already due in 30 days - "demand only" and "transfer +
    demand" should size their stockout window off the open PO's
    sooner arrival (min(93, 30)=30), not the full fresh-order lead
    time, and "wait for the late order" should be a point estimate
    off that same open PO arrival (30-5=25), not an inflated 1.5x of
    the fresh-order window."""
    options = build_options(
        transfer_qty=0.0, demand_qty=100.0, unit_rate_rs=10.0, pack_size=25,
        cover=5.0, lead_time_days=93.0, sd_lead_time_days=5.0,
        open_po_arrival_days=30.0,
    )
    by_label = {o.label: o for o in options}
    assert by_label["demand only"].days_without_stock_low == 20.0
    assert by_label["demand only"].days_without_stock_high == 30.0
    assert by_label["wait for the late order"].days_without_stock_low == 25.0
    assert by_label["wait for the late order"].days_without_stock_high == 25.0


def test_build_options_falls_back_to_lead_time_when_no_open_po():
    """No open PO (open_po_arrival_days=None) - same numbers as
    before this fix, since there's nothing to point "wait for the
    late order" at except the fresh-order lead time."""
    options = build_options(
        transfer_qty=0.0, demand_qty=100.0, unit_rate_rs=10.0, pack_size=25,
        cover=5.0, lead_time_days=20.0, sd_lead_time_days=5.0,
    )
    by_label = {o.label: o for o in options}
    assert by_label["demand only"].days_without_stock_low == 10.0
    assert by_label["demand only"].days_without_stock_high == 20.0
    assert by_label["wait for the late order"].days_without_stock_low == 10.0
    assert by_label["wait for the late order"].days_without_stock_high == 30.0
