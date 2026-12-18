"""Round 4 R5: measures the real detectors (MAD-based outlier z-score, zero-issue
+ zero-stock stockout gaps) against the seed generator's ground-truth
`injected_fault` column — which the detectors themselves never read.
"""

from sanchay.agents.a02_profiler import clean_history, fill_stockout_gaps
from sanchay.db import get_session
from sanchay.models import Issue
from sanchay.seed import seed


def _precision_recall(detected: set[int], ground_truth: set[int]) -> tuple[float, float]:
    if not detected and not ground_truth:
        return 1.0, 1.0
    tp = len(detected & ground_truth)
    precision = tp / len(detected) if detected else 0.0
    recall = tp / len(ground_truth) if ground_truth else 1.0
    return precision, recall


def test_detector_recall_against_injected_faults():
    seed()
    session = get_session()
    issues = session.query(Issue).all()

    ground_truth_wrong_entry = {i.id for i in issues if i.injected_fault == "wrong_entry"}
    ground_truth_stockout = {i.id for i in issues if i.injected_fault == "stockout_gap"}
    original_qty_by_id = {i.id: i.qty for i in issues}

    grouped = clean_history(issues)
    detected_outlier = {i.id for i in issues if i.qty != original_qty_by_id[i.id]}

    qty_before_fill = {key: [i.qty for i in series] for key, series in grouped.items()}
    values_by_pair = fill_stockout_gaps(session, grouped)
    detected_stockout = set()
    for key, series in grouped.items():
        for issue, before, after in zip(series, qty_before_fill[key], values_by_pair[key], strict=True):
            if before != after:
                detected_stockout.add(issue.id)

    precision_oe, recall_oe = _precision_recall(detected_outlier, ground_truth_wrong_entry)
    precision_sg, recall_sg = _precision_recall(detected_stockout, ground_truth_stockout)

    detected_all = detected_outlier | detected_stockout
    ground_truth_all = ground_truth_wrong_entry | ground_truth_stockout
    _, recall_all = _precision_recall(detected_all, ground_truth_all)

    assert len(ground_truth_all) > 0, "seed should have injected at least one fault to measure against"
    assert recall_all >= 0.7, (
        f"recall {recall_all:.2f} below 0.7 "
        f"(wrong_entry: p={precision_oe:.2f} r={recall_oe:.2f}, stockout: p={precision_sg:.2f} r={recall_sg:.2f})"
    )
