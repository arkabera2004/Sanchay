"""Self-checks run at the end of every generate.py invocation (Board 5
S2.20) — fails loudly (raises) rather than silently writing a bad dataset.
Also builds the SUMMARY.md the spec asks for.
"""

from __future__ import annotations

import datetime as dt
from pathlib import Path

import pandas as pd
from statsmodels.tsa.seasonal import STL


class SelfCheckError(Exception):
    pass


def _monthly_seasonal_index(series: list[float], months: list[dt.date]) -> dict[int, float]:
    """A multiplicative seasonal factor per calendar month (1-12) from the
    pair's own 36-month STL decomposition, used to deseasonalize its
    weekly UDM series before comparing recent weeks to older ones."""
    index = pd.DatetimeIndex([dt.datetime(m.year, m.month, m.day) for m in months])
    result = STL(pd.Series(series, index=index), period=12, robust=True).fit()
    level = sum(series) / len(series)
    by_month: dict[int, list[float]] = {}
    for month, value in zip(months, result.seasonal, strict=True):
        by_month.setdefault(month.month, []).append(value)
    return {m: 1 + (sum(vals) / len(vals)) / level for m, vals in by_month.items()}


def _hero_weekly_shift_ratio(udm_rows: list[dict], hero_key: tuple[str, str], monthly_series: list[float], months: list[dt.date]) -> float:
    """Last six weeks' deseasonalized UDM issues vs. the six weeks before
    that (Board 5's own self-check), not the monthly series."""
    seasonal_index = _monthly_seasonal_index(monthly_series, months)
    hero_rows = [r for r in udm_rows if (r["pl_number"], r["depot_code"]) == hero_key]
    last_date = max(dt.date.fromisoformat(r["date"]) for r in hero_rows)
    week_start = last_date - dt.timedelta(days=7 * 12 - 1)

    weekly = [0.0] * 12
    for r in hero_rows:
        offset = (dt.date.fromisoformat(r["date"]) - week_start).days // 7
        if 0 <= offset < 12:
            sign = 1 if r["kind"] == "issue" else -1 if r["kind"] == "return" else 0
            weekly[offset] += sign * r["qty"]

    deseasonalized = [weekly[i] / seasonal_index[(week_start + dt.timedelta(days=7 * i)).month] for i in range(12)]
    recent, prior = sum(deseasonalized[-6:]) / 6, sum(deseasonalized[-12:-6]) / 6
    return recent / prior


def run_self_checks(
    depots, vendors, items, pairs, sim, series: dict, months: list[dt.date], issue_rows: list[dict], udm_rows: list[dict],
    params: dict | None = None, fleet_ratio: dict | None = None, overhaul_ratio: dict | None = None,
    true_exception_targets: list[tuple[str, str, str]] | None = None,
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

    from genlib.planted import DONOR_PAIRS, HERO_DEPOT, HERO_PL, NAMED_ITEMS

    hero_key = (HERO_PL, HERO_DEPOT)
    check("hero on hand = 820", sim.stock_today.get(hero_key) == 820, str(sim.stock_today.get(hero_key)))
    hero_aac = round(12 * sum(series[hero_key][:24]) / 24)
    check("hero AAC on record = 14,400", hero_aac == 14400, str(hero_aac))
    hero_ratio = _hero_weekly_shift_ratio(udm_rows, hero_key, series[hero_key], months)
    check("hero UDM issues up 20-24% over the last six weeks, deseasonalized", 1.20 <= hero_ratio <= 1.24, f"ratio {hero_ratio:.3f}")

    hero_orders = [o for o in sim.orders if o.pl_number == HERO_PL and o.depot_code == HERO_DEPOT and o.status == "open"]
    check("hero has an open PO from Vendor 1042 for 4,000", len(hero_orders) == 1 and hero_orders[0].qty == 4000, str(hero_orders))

    donor_on_hand = sim.stock_today.get((HERO_PL, "WD-D"))
    check("Depot D holds a real surplus of the hero item", donor_on_hand is not None and donor_on_hand > sim.stock_today[hero_key] * 3, str(donor_on_hand))

    pairs_by_key = {(p.pl_number, p.depot_code) for p in pairs}
    for pl, _desc, _family, _crit, _rate, _pattern, depot in NAMED_ITEMS:
        check(f"named item {pl} exists at {depot}", (pl, depot) in pairs_by_key)
    for pl, donor_depot, _target_days in DONOR_PAIRS:
        check(f"donor pair {pl} exists at {donor_depot}", (pl, donor_depot) in pairs_by_key)

    pair_months = len(pairs) * len(months)
    gt_share = len(sim.groundtruth_events) / pair_months
    check("groundtruth events are a minority of pair-months", gt_share < 0.10, f"{gt_share:.3f}")

    if params is not None and true_exception_targets is not None:
        from genlib.true_exceptions import count_true_exceptions

        count, breakdown = count_true_exceptions(sim, pairs, items, vendors, params, fleet_ratio, overhaul_ratio, months, len(months) - 12)
        check("exactly 14 true-parameter exceptions", count == 14, f"got {count}, breakdown {breakdown}")
        expected = {"under 30 days": 3, "safety": 5, "transfer possible": 4, "low confidence": 2}
        check("true-exception breakdown is 3 under 30 / 5 safety / 4 transfer / 2 low confidence", breakdown == expected, str(breakdown))

    return lines


def write_summary(out: Path, check_lines: list[str], counts: dict) -> None:
    lines = ["# Generator run summary", "", "## Row counts", ""]
    for name, n in counts.items():
        lines.append(f"- {name}: {n:,}")
    lines += ["", "## Self-checks", ""]
    lines += [f"- {line}" for line in check_lines]
    (out / "SUMMARY.md").write_text("\n".join(lines) + "\n")
