import json
import subprocess
import sys
import time
from pathlib import Path

GENERATOR = Path(__file__).parent.parent.parent / "data" / "sanchay" / "generate.py"


def test_generator_runtime_under_two_minutes(tmp_path):
    start = time.time()
    subprocess.run([sys.executable, str(GENERATOR), "--out", str(tmp_path)], check=True, capture_output=True)
    elapsed = time.time() - start
    assert elapsed < 120, f"generator took {elapsed:.1f}s, over the 2-minute budget"


def test_summary_md_is_written_with_all_checks_passing(generated_data_dir):
    summary = (generated_data_dir / "SUMMARY.md").read_text()
    assert "FAIL" not in summary
    assert "2,840 item-depot pairs" in summary
    assert "hero on hand = 820" in summary


def test_variants_have_the_right_extract_status(generated_data_dir):
    variants = generated_data_dir / "variants"

    udm_empty = json.loads((variants / "udm_f_empty" / "extract_status.json").read_text())
    assert udm_empty["udm"]["rows"] == 0
    assert udm_empty["imms"]["rows"] > 0

    stale = json.loads((variants / "imms_stale" / "extract_status.json").read_text())
    assert stale["imms"]["rows"] > 0  # extract ran, just old
    import datetime as dt

    as_of = dt.date(2026, 12, 7)
    last_extract = dt.date.fromisoformat(stale["imms"]["last_extract"])
    assert (as_of - last_extract).days >= 2

    first_use = json.loads((variants / "empty_first_use" / "extract_status.json").read_text())
    assert first_use == {}
