import csv
import hashlib
import subprocess
import sys
from collections import Counter
from pathlib import Path

GENERATOR = Path(__file__).parent.parent.parent / "data" / "sanchay" / "generate.py"


def _run_generator(out_dir: Path) -> None:
    subprocess.run([sys.executable, str(GENERATOR), "--out", str(out_dir)], check=True, capture_output=True)


def _read_csv(path: Path) -> list[dict]:
    with path.open() as f:
        return list(csv.DictReader(f))


def test_entity_counts(generated_data_dir):
    assert len(_read_csv(generated_data_dir / "depots.csv")) == 12
    assert len(_read_csv(generated_data_dir / "vendors.csv")) == 180
    assert len(_read_csv(generated_data_dir / "items.csv")) == 260
    assert len(_read_csv(generated_data_dir / "item_depot.csv")) == 2840


def test_vendors_has_25_unreliable(generated_data_dir):
    vendors = _read_csv(generated_data_dir / "vendors.csv")
    unreliable = [v for v in vendors if v["unreliable"] == "True"]
    assert len(unreliable) == 25
    for v in unreliable:
        assert float(v["late_share"]) > 0.40


def test_item_depot_counts_per_depot_within_range(generated_data_dir):
    pairs = _read_csv(generated_data_dir / "item_depot.csv")
    counts = Counter(p["depot_code"] for p in pairs)
    assert len(counts) == 12
    for depot, count in counts.items():
        assert 190 <= count <= 252, f"{depot} has {count} pairs"


def test_groundtruth_pattern_params_has_one_row_per_pair(generated_data_dir):
    rows = _read_csv(generated_data_dir / "groundtruth_pattern_params.csv")
    assert len(rows) == 2840
    seasonal = [r for r in rows if r["pattern"] == "Seasonal"]
    lumpy = [r for r in rows if r["pattern"] == "Lumpy"]
    new = [r for r in rows if r["pattern"] == "New"]
    assert all(float(r["season_amp"]) != 0 or float(r["fleet_coef"]) != 0 for r in seasonal[:5])
    assert all(float(r["lumpy_p"]) > 0 for r in lumpy)
    assert all(r["analog_pl"] for r in new)


def test_determinism_two_runs_produce_identical_output(tmp_path):
    # The one test that genuinely needs two independent runs.
    out1, out2 = tmp_path / "run1", tmp_path / "run2"
    _run_generator(out1)
    _run_generator(out2)
    for name in ["depots.csv", "vendors.csv", "items.csv", "item_depot.csv"]:
        h1 = hashlib.md5((out1 / name).read_bytes()).hexdigest()
        h2 = hashlib.md5((out2 / name).read_bytes()).hexdigest()
        assert h1 == h2, f"{name} differs between runs"
