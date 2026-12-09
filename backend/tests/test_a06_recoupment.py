from sanchay.agents.a06_recoupment import _round_qty, find_transfer_sources
from sanchay.node import current_run_id


def test_round_qty_rounds_to_nearest_100():
    assert _round_qty(917.6) == 900
    assert _round_qty(4187.98) == 4200
    assert _round_qty(49) == 0
    assert _round_qty(51) == 100


def test_find_transfer_sources_picks_same_item_different_depot():
    net_req = {(1, 1): 5000.0}
    surplus = {(1, 2): 900.0, (2, 2): 5000.0}  # item 2's surplus must not leak into item 1's need

    token = current_run_id.set("test")
    try:
        sources = find_transfer_sources(net_req, surplus)
    finally:
        current_run_id.reset(token)

    assert sources[(1, 1)] == ((1, 2), 900.0)
