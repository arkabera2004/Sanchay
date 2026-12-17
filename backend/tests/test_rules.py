from sanchay.rules import get_rule, load_rules

VALID_STATUSES = {"official", "assumed", "to_verify"}


def test_every_rule_loads():
    rules = load_rules()
    assert len(rules) > 0
    for rule_id, rule in rules.items():
        assert rule.id == rule_id
        assert rule.status in VALID_STATUSES
        assert rule.description


def test_every_official_rule_has_a_url():
    for rule in load_rules().values():
        if rule.status == "official":
            assert rule.source_url, f"{rule.id} is 'official' but has no source_url"


def test_get_rule_known_id():
    rule = get_rule("transfer_donor_margin")
    assert rule.value == 0.5
    assert rule.status == "assumed"


def test_get_rule_unknown_id_raises():
    try:
        get_rule("not_a_real_rule")
        raise AssertionError("expected KeyError")
    except KeyError:
        pass
