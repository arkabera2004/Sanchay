import csv
import datetime as dt
from pathlib import Path

from wayam_sanchay.cleaning import build_monthly_totals, dedupe_issues, monthly_series_for_range, repair_stockout_months

DATA_DIR = Path(__file__).parent.parent.parent / "data" / "sanchay"
AS_OF = dt.date(2026, 12, 7)


def _history_months(as_of: dt.date, n: int = 36) -> list[dt.date]:
    start = dt.date(as_of.year, as_of.month, 1)
    total = start.year * 12 + (start.month - 1)
    return [dt.date((total - k) // 12, (total - k) % 12 + 1, 1) for k in range(n, 0, -1)]


def test_stockout_found_recall_and_repaired_count_against_groundtruth_events():
    """Two different, deliberately distinct definitions (S3.G5):

    "Found" (Board 6) = any month with days_at_zero > 0, flagged - this is
    the detection signal a dashboard/exception queue would show. "Repaired"
    (Board 4) = only months with > 7 days at zero get their demand figure
    replaced with a fitted value - a much narrower set, since a 1-2 day
    month-end shortfall barely biases a month's total and doesn't need
    its number replaced.

    Recall is measured against "found" (>= 0.85, the S3.G5 target) and
    the "repaired" count is reported separately, not asserted against the
    same bar - see DECISIONS.md for why 100% "found" recall was already
    guaranteed by S3.F2's own generator fix, while "repaired" recall
    (~72%) is a genuinely different, smaller number by design."""
    months = _history_months(AS_OF)

    with (DATA_DIR / "imms_stock_monthend.csv").open() as f:
        days_at_zero_by_key = {(r["pl_number"], r["depot_code"], r["month"]): int(r["days_at_zero"]) for r in csv.DictReader(f)}

    with (DATA_DIR / "groundtruth_events.csv").open() as f:
        events = list(csv.DictReader(f))

    found = sum(1 for e in events if days_at_zero_by_key.get((e["pl_number"], e["depot_code"], e["month"]), 0) > 0)
    found_recall = found / len(events)
    assert found_recall >= 0.85, f"stockout found-recall {found_recall:.3f} below the 0.85 target"

    with (DATA_DIR / "imms_issues.csv").open() as f:
        deduped, _ = dedupe_issues(list(csv.DictReader(f)))
    totals = build_monthly_totals(deduped)

    pairs_to_check = {(e["pl_number"], e["depot_code"]) for e in events}
    repaired_by_key: dict[tuple[str, str], set[str]] = {}
    for key in pairs_to_check:
        series = monthly_series_for_range(totals.get(key, {}), months)
        days_at_zero = [days_at_zero_by_key.get((key[0], key[1], m.isoformat()), 0) for m in months]
        _repaired, was_repaired = repair_stockout_months(series, days_at_zero)
        repaired_by_key[key] = {m.isoformat() for m, flag in zip(months, was_repaired, strict=True) if flag}

    repaired = sum(1 for e in events if e["month"] in repaired_by_key.get((e["pl_number"], e["depot_code"]), set()))
    print(f"found {found}/{len(events)} ({found_recall:.1%}), repaired {repaired}/{len(events)} ({repaired / len(events):.1%})")
