"""Self-checks run at the end of every generate.py invocation (Board 5
S2.20) — fails loudly (raises) rather than silently writing a bad dataset.
Also builds the SUMMARY.md the spec asks for.
"""

from __future__ import annotations

import datetime as dt
from pathlib import Path


class SelfCheckError(Exception):
    pass


def run_self_checks(
    depots, vendors, items, pairs, sim, series: dict, months: list[dt.date], issue_rows: list[dict], udm_rows: list[dict],
) -> list[str]:
    """Returns a list of pass/fail lines; raises SelfCheckError on the first
    hard failure (counts, negative stock, receipts > ordered)."""
    lines = []

    def check(name: str, condition: bool, detail: str = "") -> None:
        status = "PASS" if condition else "FAIL"
        lines.append(f"[{status}] {name}{(' - ' + detail) if detail else ''}")
        if not condition:
            raise SelfCheckError(f"{name}: {detail}")

    check("12 depots", len(depots) == 12)
    check("180 vendors", len(vendors) == 180)
    check("260 items", len(items) == 260)
    check("2,840 item-depot pairs", len(pairs) == 2840, f"got {len(pairs)}")

    neg_stock = [v for vals in sim.monthend.values() for v in vals if v < 0]
    check("stock never negative", len(neg_stock) == 0, f"{len(neg_stock)} negative values")

    received_by_po: dict[str, float] = {}
    ordered_by_po = {o.po_no: o.qty for o in sim.orders}
    for r in sim.receipts:
        received_by_po[r["po_no"]] = received_by_po.get(r["po_no"], 0) + r["qty"]
    over_receipt = [po for po, qty in received_by_po.items() if qty > ordered_by_po.get(po, 0) * 1.05]
    check("receipts <= 105% of ordered", len(over_receipt) == 0, f"{len(over_receipt)} POs over-received")

    from genlib.planted import HERO_DEPOT, HERO_PL

    hero_key = (HERO_PL, HERO_DEPOT)
    check("hero on hand = 820", sim.stock_today.get(hero_key) == 820, str(sim.stock_today.get(hero_key)))
    hero_aac = round(12 * sum(series[hero_key][:24]) / 24)
    check("hero AAC on record = 14,400", hero_aac == 14400, str(hero_aac))
    # Year-over-year, same two calendar months, so the monsoon-season shape
    # (both months here are outside Jul-Sep either year) doesn't confound
    # the +22% level-shift check with the seasonal swing.
    hero_recent = sum(series[hero_key][-2:]) / 2
    hero_year_ago = sum(series[hero_key][-14:-12]) / 2
    check("hero issues up ~20-24% recently", 1.15 <= hero_recent / hero_year_ago <= 1.30, f"ratio {hero_recent / hero_year_ago:.3f}")
    # The other named items/donor pairs are checked by tests/sanchay/test_planted_cases.py.

    pair_months = len(pairs) * len(months)
    gt_share = len(sim.groundtruth_events) / pair_months
    check("groundtruth events are a minority of pair-months", gt_share < 0.10, f"{gt_share:.3f}")

    return lines


def write_summary(out: Path, check_lines: list[str], counts: dict) -> None:
    lines = ["# Generator run summary", "", "## Row counts", ""]
    for name, n in counts.items():
        lines.append(f"- {name}: {n:,}")
    lines += ["", "## Self-checks", ""]
    lines += [f"- {line}" for line in check_lines]
    (out / "SUMMARY.md").write_text("\n".join(lines) + "\n")
