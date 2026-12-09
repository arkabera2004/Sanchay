from sanchay.agents.a02_profiler import _classify_one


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
