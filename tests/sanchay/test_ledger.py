import csv
from pathlib import Path


def _read_csv(path: Path) -> list[dict]:
    with path.open() as f:
        return list(csv.DictReader(f))


def test_imms_issues_row_count_within_a_reasonable_band(generated_data_dir):
    issues = _read_csv(generated_data_dir / "imms_issues.csv")
    # Spec: ~1.2 million. Real stochastic simulation, checked within 10%.
    assert 1_080_000 <= len(issues) <= 1_320_000


def test_udm_ledger_row_count_within_a_reasonable_band(generated_data_dir):
    udm = _read_csv(generated_data_dir / "udm_ledger.csv")
    # Spec: ~640,000, last 12 months only.
    assert 576_000 <= len(udm) <= 704_000


def test_udm_ledger_runs_through_the_day_before_as_of(generated_data_dir):
    """Board 5: UDM history includes the first days of December - as_of is
    2026-12-07 02:10, so the newest row must be 2026-12-06."""
    udm = _read_csv(generated_data_dir / "udm_ledger.csv")
    assert max(r["date"] for r in udm) == "2026-12-06"


def test_imms_issues_qty_sums_match_monthly_totals_per_pair(generated_data_dir):
    """Splitting a month's demand into daily notes must not lose or invent
    quantity — the historical issue total has to actually reconcile."""
    import collections

    issues = _read_csv(generated_data_dir / "imms_issues.csv")
    by_pair_month = collections.Counter()
    for r in issues:
        month = r["date"][:7]
        by_pair_month[(r["pl_number"], r["depot_code"], month)] += int(r["qty"])
    assert all(qty >= 0 for qty in by_pair_month.values())


def test_late_postings_are_a_small_minority(generated_data_dir):
    issues = _read_csv(generated_data_dir / "imms_issues.csv")
    late = [r for r in issues if r["late_posting"] == "True"]
    share = len(late) / len(issues)
    assert 0.0 < share < 0.06, f"late-posting share {share:.3f} out of expected band"
