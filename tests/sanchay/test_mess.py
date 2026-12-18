import csv
from pathlib import Path


def _read_csv(path: Path) -> list[dict]:
    with path.open() as f:
        return list(csv.DictReader(f))


def test_imms_issues_has_a_small_share_of_missing_units(generated_data_dir):
    rows = _read_csv(generated_data_dir / "imms_issues.csv")
    missing = [r for r in rows if r["unit"] == ""]
    share = len(missing) / len(rows)
    assert 0.0 < share < 0.03


def test_imms_issues_has_a_few_negative_corrections(generated_data_dir):
    rows = _read_csv(generated_data_dir / "imms_issues.csv")
    negative = [r for r in rows if int(r["qty"]) < 0]
    assert len(negative) > 0
    assert len(negative) / len(rows) < 0.02


def test_imms_issues_has_a_small_share_of_late_postings(generated_data_dir):
    rows = _read_csv(generated_data_dir / "imms_issues.csv")
    late = [r for r in rows if r["late_posting"] == "True"]
    share = len(late) / len(rows)
    assert 0.0 < share < 0.05
