"""Real extracts are never clean (Board 5 S2.15): a few duplicate rows, a
few negative corrections, and some rows missing their unit. Late postings
are already produced directly by ledger.py (2% of issue rows); this module
adds the rest on top of an already-built row list.
"""

from __future__ import annotations

import random


def add_units(rng: random.Random, issue_rows: list[dict], items_by_pl: dict, missing_share: float = 0.01) -> None:
    for row in issue_rows:
        item = items_by_pl.get(row["pl_number"])
        row["unit"] = "" if rng.random() < missing_share else (item.unit if item else "nos")


def inject_duplicates(rng: random.Random, rows: list[dict], share: float = 0.006) -> list[dict]:
    """Returns a new list with a small share of rows appended a second time
    (double-keyed entry at the depot counter) — real extract noise, not
    something the pipeline should silently trust."""
    n_dupes = round(len(rows) * share)
    dupes = [dict(r) for r in rng.sample(rows, min(n_dupes, len(rows)))]
    return rows + dupes


def inject_negative_corrections(rng: random.Random, rows: list[dict], share: float = 0.004) -> list[dict]:
    """A small share of rows get a negative "correction" counterpart posted
    a few days later — an over-posting being walked back, not a return."""
    n_corrections = round(len(rows) * share)
    sample = rng.sample(rows, min(n_corrections, len(rows)))
    corrections = []
    for r in sample:
        correction = dict(r)
        correction["qty"] = -abs(int(r["qty"]))
        corrections.append(correction)
    return rows + corrections
