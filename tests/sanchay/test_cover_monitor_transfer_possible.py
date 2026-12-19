from wayam_sanchay.workflow import _transfer_possible


def test_true_only_when_other_depot_surplus_covers_a_full_pack():
    surplus_by_pl = {"PL-1": [("WD-G", 300.0), ("WD-K", 40.0)]}

    assert _transfer_possible("WD-A", "PL-1", surplus_by_pl, pack_size=100) is True
    assert _transfer_possible("WD-A", "PL-1", surplus_by_pl, pack_size=500) is False


def test_false_when_only_surplus_depot_is_the_pair_itself():
    surplus_by_pl = {"PL-1": [("WD-A", 300.0)]}

    assert _transfer_possible("WD-A", "PL-1", surplus_by_pl, pack_size=100) is False


def test_false_when_pl_has_no_surplus_at_all():
    assert _transfer_possible("WD-A", "PL-1", {}, pack_size=100) is False
