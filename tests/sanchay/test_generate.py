import csv
import hashlib
import subprocess
import sys
from pathlib import Path

GENERATOR = Path(__file__).parent.parent.parent / "data" / "sanchay" / "generate.py"


def _run_generator(out_dir: Path) -> None:
    subprocess.run([sys.executable, str(GENERATOR), "--out", str(out_dir)], check=True, capture_output=True)


def _read_csv(path: Path) -> list[dict]:
    with path.open() as f:
        return list(csv.DictReader(f))


def test_entity_counts(tmp_path):
    _run_generator(tmp_path)
    assert len(_read_csv(tmp_path / "depots.csv")) == 12
    assert len(_read_csv(tmp_path / "vendors.csv")) == 180
    assert len(_read_csv(tmp_path / "items.csv")) == 260
    assert len(_read_csv(tmp_path / "item_depot.csv")) == 2840


def test_vendors_has_25_unreliable(tmp_path):
    _run_generator(tmp_path)
    vendors = _read_csv(tmp_path / "vendors.csv")
    unreliable = [v for v in vendors if v["unreliable"] == "True"]
    assert len(unreliable) == 25
    for v in unreliable:
        assert float(v["late_share"]) > 0.40


def test_item_depot_counts_per_depot_within_range(tmp_path):
    _run_generator(tmp_path)
    pairs = _read_csv(tmp_path / "item_depot.csv")
    from collections import Counter

    counts = Counter(p["depot_code"] for p in pairs)
    assert len(counts) == 12
    for depot, count in counts.items():
        assert 190 <= count <= 252, f"{depot} has {count} pairs"


def test_determinism_two_runs_produce_identical_output(tmp_path):
    out1, out2 = tmp_path / "run1", tmp_path / "run2"
    _run_generator(out1)
    _run_generator(out2)
    for name in ["depots.csv", "vendors.csv", "items.csv", "item_depot.csv"]:
        h1 = hashlib.md5((out1 / name).read_bytes()).hexdigest()
        h2 = hashlib.md5((out2 / name).read_bytes()).hexdigest()
        assert h1 == h2, f"{name} differs between runs"
