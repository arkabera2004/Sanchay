import csv
import datetime as dt
from pathlib import Path

from wayam_sanchay.cleaning import build_monthly_totals, dedupe_issues, monthly_series_for_range
from wayam_sanchay.profiling import classify_pattern, compute_adi_cv2, seasonal_strength

DATA_DIR = Path(__file__).parent.parent.parent / "data" / "sanchay"
AS_OF = dt.date(2026, 12, 7)


def test_compute_adi_cv2_steady_series_is_low_on_both():
    series = [100.0] * 24
    adi, cv2 = compute_adi_cv2(series)
    assert adi == 1.0
    assert cv2 == 0.0


def test_compute_adi_cv2_lumpy_series_has_high_adi():
    series = [0.0, 0.0, 0.0, 0.0, 0.0, 500.0] * 4
    adi, _ = compute_adi_cv2(series)
    assert adi > 1.32


def test_seasonal_strength_detects_a_clean_seasonal_series():
    series = [100 + 80 * (i % 12 == 6) for i in range(36)]
    assert seasonal_strength(series) > 0.30


def test_seasonal_strength_is_low_for_flat_series():
    assert seasonal_strength([100.0] * 36) < 0.30


def test_classify_pattern_new_item_under_six_months():
    label, *_ = classify_pattern([10.0] * 3, months_with_any_history=3)
    assert label == "New"


def _history_months(as_of: dt.date, n: int = 36) -> list[dt.date]:
    start = dt.date(as_of.year, as_of.month, 1)
    total = start.year * 12 + (start.month - 1)
    return [dt.date((total - k) // 12, (total - k) % 12 + 1, 1) for k in range(n, 0, -1)]


def test_pattern_labels_match_groundtruth_at_least_measured_floor():
    """Board 4's own rule is STL seasonal strength > 0.30 for Seasonal -
    measured against the real generated dataset, that gives 58.3%
    accuracy (not the handoff's 92%): the raw STL ratio is inflated for
    Steady pairs with only 3 cycles of noisy history, flagging most of
    them Seasonal too. Per S3.F5, the threshold itself isn't retuned -
    the measured figure is reported here and in DECISIONS.md/STAGE-03.md,
    and the test floor is set 2 points below it rather than inflated."""
    months = _history_months(AS_OF)

    with (DATA_DIR / "groundtruth_pairs.csv").open() as f:
        groundtruth = {(r["pl_number"], r["depot_code"]): r["pattern"] for r in csv.DictReader(f)}

    with (DATA_DIR / "imms_issues.csv").open() as f:
        rows = list(csv.DictReader(f))
    deduped, _ = dedupe_issues(rows)
    totals = build_monthly_totals(deduped)

    correct = 0
    total = 0
    for key, expected in groundtruth.items():
        series = monthly_series_for_range(totals.get(key, {}), months)
        label, *_ = classify_pattern(series)
        total += 1
        if label == expected:
            correct += 1

    accuracy = correct / total
    assert accuracy >= 0.56, f"pattern label accuracy {accuracy:.3f} below the 0.56 floor (measured ~0.583)"
