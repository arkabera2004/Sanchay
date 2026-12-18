import subprocess
import sys
from pathlib import Path

import pytest

GENERATOR = Path(__file__).parent.parent.parent / "data" / "sanchay" / "generate.py"


@pytest.fixture(scope="session")
def generated_data_dir(tmp_path_factory) -> Path:
    """Runs the (deterministic) generator exactly once for the whole test
    session — it takes several seconds, and every generator test uses the
    same seed, so there's no reason to re-run it per test."""
    out_dir = tmp_path_factory.mktemp("sanchay_data")
    subprocess.run([sys.executable, str(GENERATOR), "--out", str(out_dir)], check=True, capture_output=True)
    return out_dir
