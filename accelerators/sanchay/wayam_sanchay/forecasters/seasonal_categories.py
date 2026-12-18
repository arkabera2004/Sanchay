"""Categorical features for the Seasonal model (Board 4 S4R.07): item
family, criticality, and depot - LightGBM can split on these directly
as categories, no one-hot encoding needed.
"""

from __future__ import annotations

import csv
from pathlib import Path

CATEGORY_FEATURE_NAMES = ["family", "criticality", "depot"]


def load_item_categories(data_dir: Path) -> dict[str, dict[str, str]]:
    """{pl_number: {"family": ..., "criticality": ...}}."""
    path = data_dir / "items.csv"
    out: dict[str, dict[str, str]] = {}
    with path.open(newline="") as f:
        for row in csv.DictReader(f):
            out[row["pl_number"]] = {"family": row["family"], "criticality": row["criticality"]}
    return out


def category_row(pl_number: str, depot: str, items: dict[str, dict[str, str]]) -> list[str]:
    """[family, criticality, depot], "unknown" for an item not found."""
    item = items.get(pl_number, {"family": "unknown", "criticality": "unknown"})
    return [item["family"], item["criticality"], depot]
