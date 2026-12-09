from sanchay.agents.a01_intake import ItemDepotPair
from sanchay.agents.a02_profiler import DemandSeries
from sanchay.agents.a03_forecaster import partition_by_history
from sanchay.node import current_run_id


def test_partition_by_history_splits_on_min_months():
    long_series = DemandSeries(pair=ItemDepotPair(1, 1), values=[10.0] * 12, pattern="steady")
    short_series = DemandSeries(pair=ItemDepotPair(2, 1), values=[10.0] * 5, pattern="new")

    token = current_run_id.set("test")
    try:
        enough, insufficient = partition_by_history({(1, 1): long_series, (2, 1): short_series})
    finally:
        current_run_id.reset(token)

    assert enough == [long_series]
    assert insufficient == [short_series]
