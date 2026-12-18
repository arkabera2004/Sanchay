import csv
import datetime as dt
import random
from collections import Counter
from pathlib import Path

from wayam_sanchay.cleaning import build_monthly_totals, dedupe_issues, monthly_series_for_range
from wayam_sanchay.profiling import classify_pattern, compute_adi_cv2, seasonal_anova_pvalue, seasonal_strength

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


def test_seasonal_anova_pvalue_is_significant_for_a_clean_seasonal_series():
    series = [100 + 80 * (i % 12 == 6) for i in range(36)]
    assert seasonal_anova_pvalue(series) < 0.01


def test_seasonal_anova_pvalue_is_not_significant_for_noise():
    rng = random.Random(42)
    series = [100 + rng.uniform(-10, 10) for _ in range(36)]
    assert seasonal_anova_pvalue(series) >= 0.01


def _history_months(as_of: dt.date, n: int = 36) -> list[dt.date]:
    start = dt.date(as_of.year, as_of.month, 1)
    total = start.year * 12 + (start.month - 1)
    return [dt.date((total - k) // 12, (total - k) % 12 + 1, 1) for k in range(n, 0, -1)]


def test_pattern_labels_held_out_accuracy_and_confusion_matrix():
    """S3.G4 tuned SEASONAL_SMOOTHER (7) on a random half of
    groundtruth_pairs.csv (seed 73), scored here on the OTHER half.
    S3.H1 added a fixed significance gate (ANOVA p < 0.01 on the
    detrended series, not tuned against groundtruth) alongside Board 4's
    0.30 F_s threshold, since F_s alone lands ~0.33 on pure noise with
    only 3 observations per calendar month. Measured held-out accuracy
    is ~87.5%, not the handoff's 92% - see DECISIONS.md/STAGE-03.md for
    the full confusion matrix and the worst remaining misclassifications.
    The floor here is 2 points below the measured figure."""
    months = _history_months(AS_OF)

    with (DATA_DIR / "groundtruth_pairs.csv").open() as f:
        groundtruth = {(r["pl_number"], r["depot_code"]): r["pattern"] for r in csv.DictReader(f)}

    with (DATA_DIR / "imms_issues.csv").open() as f:
        rows = list(csv.DictReader(f))
    deduped, _ = dedupe_issues(rows)
    totals = build_monthly_totals(deduped)

    keys = list(groundtruth.keys())
    random.Random(73).shuffle(keys)
    holdout_keys = keys[len(keys) // 2 :]

    confusion: Counter[tuple[str, str]] = Counter()
    correct = 0
    for key in holdout_keys:
        series = monthly_series_for_range(totals.get(key, {}), months)
        label, *_ = classify_pattern(series)
        confusion[(groundtruth[key], label)] += 1
        if label == groundtruth[key]:
            correct += 1

    accuracy = correct / len(holdout_keys)
    assert accuracy >= 0.85, f"held-out pattern label accuracy {accuracy:.3f} below the 0.85 floor (measured ~0.875)"
