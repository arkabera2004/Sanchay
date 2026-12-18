"""Agent 02 — Demand Profiler. Five nodes (Section 3.2).

Each node runs once per weekly run, over every item-depot pair in the
working set — not once per pair — so node_runs stays at "40 nodes per
run", matching the Agent runs graph.
"""

from __future__ import annotations

import statistics
from collections import defaultdict
from dataclasses import dataclass

from sqlalchemy.orm import Session

from sanchay.agents.a01_intake import ItemDepotPair
from sanchay.models import Issue, Item, ItemProfile, StockPosition
from sanchay.node import node, record
from sanchay.rules import get_rule

MAD_Z_THRESHOLD = 3.5


@dataclass
class DemandSeries:
    pair: ItemDepotPair
    values: list[float]
    pattern: str = ""
    demand_class: str = ""


def _group_issues(issues: list[Issue]) -> dict[tuple[int, int], list[Issue]]:
    grouped: dict[tuple[int, int], list[Issue]] = defaultdict(list)
    for issue in issues:
        grouped[(issue.item_id, issue.depot_id)].append(issue)
    for key in grouped:
        grouped[key].sort(key=lambda i: i.date)
    return grouped


def mad_z_scores(values: list[float]) -> list[float]:
    """Modified (MAD-based) z-score per Iglewicz & Hoaglin — robust to the outliers
    themselves, unlike a plain mean/stdev z-score."""
    if not values:
        return []
    median = statistics.median(values)
    mad = statistics.median(abs(v - median) for v in values)
    if mad == 0:
        return [0.0] * len(values)
    return [0.6745 * (v - median) / mad for v in values]


@node("Agent 02", "Clean history")
def clean_history(issues: list[Issue]) -> dict[tuple[int, int], list[Issue]]:
    """Detects outliers with a robust MAD-based z-score (Round 4 R5) — no longer
    reads the ground-truth `injected_fault` flag, which exists only for the
    detector-accuracy test to check against."""
    grouped = _group_issues(issues)
    fixed = 0
    for series in grouped.values():
        qtys = [i.qty for i in series]
        if len(qtys) < 4:
            continue
        z_scores = mad_z_scores(qtys)
        good = [q for q, z in zip(qtys, z_scores, strict=True) if abs(z) <= MAD_Z_THRESHOLD]
        median = statistics.median(good) if good else statistics.median(qtys)
        for i, z in zip(series, z_scores, strict=True):
            if abs(z) > MAD_Z_THRESHOLD:
                i.qty = median
                fixed += 1
    record(rows_in=len(issues), rows_out=len(issues), notes=f"winsorized {fixed} outlier rows (MAD z-score > {MAD_Z_THRESHOLD})")
    return grouped


@node("Agent 02", "Fill stockout gaps")
def fill_stockout_gaps(
    session: Session, grouped: dict[tuple[int, int], list[Issue]]
) -> dict[tuple[int, int], list[float]]:
    """A zero-issue month is treated as hidden demand (not genuine zero demand) when
    a stock_positions reading for that item/depot/month shows on_hand == 0 (Round 4
    R5) — reads the real source table, not the ground-truth `injected_fault` flag."""
    item_ids = {key[0] for key in grouped}
    zero_stock_dates: dict[tuple[int, int], set] = defaultdict(set)
    if item_ids:
        zero_positions = (
            session.query(StockPosition).filter(StockPosition.item_id.in_(item_ids), StockPosition.on_hand == 0).all()
        )
        for p in zero_positions:
            zero_stock_dates[(p.item_id, p.depot_id)].add(p.date)

    result: dict[tuple[int, int], list[float]] = {}
    filled = 0
    for key, series in grouped.items():
        values = [i.qty for i in series]
        zero_dates = zero_stock_dates.get(key, set())
        for idx, issue in enumerate(series):
            if issue.qty == 0 and issue.date in zero_dates:
                neighbors = [v for j, v in enumerate(values) if j != idx and abs(j - idx) <= 3]
                if neighbors:
                    values[idx] = statistics.median(neighbors)
                    filled += 1
        result[key] = values
    record(rows_in=len(grouped), rows_out=len(result), notes=f"imputed {filled} stockout-gap rows (zero issues + zero stock on hand)")
    return result


def _has_seasonal_swing(values: list[float], threshold: float = 0.12) -> bool:
    mean = statistics.fmean(values)
    if not mean:
        return False
    monthly_means: dict[int, list[float]] = defaultdict(list)
    for idx, v in enumerate(values):
        monthly_means[idx % 12].append(v)
    swings = [abs(statistics.fmean(vs) - mean) / mean for vs in monthly_means.values()]
    return bool(swings) and max(swings) > threshold


def _classify_one(values: list[float]) -> str:
    if len(values) < 12:
        return "new"
    mean = statistics.fmean(values) or 1.0
    cv = statistics.pstdev(values) / mean
    zero_share = sum(1 for v in values if v == 0) / len(values)
    if zero_share > 0.25 or cv > 0.6:
        return "lumpy"
    if len(values) >= 24 and _has_seasonal_swing(values):
        return "seasonal"
    return "steady"


@node("Agent 02", "Classify demand")
def classify_demand(series_by_pair: dict[tuple[int, int], list[float]]) -> dict[tuple[int, int], str]:
    patterns = {key: _classify_one(values) for key, values in series_by_pair.items()}
    record(rows_in=len(series_by_pair), rows_out=len(patterns))
    return patterns


def annual_issue_values(
    series_by_pair: dict[tuple[int, int], list[float]], items_by_id: dict[int, Item]
) -> dict[tuple[int, int], float]:
    """unit_price x sum of the last 12 months' (cleaned, gap-filled) issues — Round 4 R3."""
    result = {}
    for key, values in series_by_pair.items():
        item = items_by_id.get(key[0])
        price = item.unit_price if item else 0.0
        result[key] = price * sum(values[-12:])
    return result


def classify_abc(annual_value_by_key: dict[tuple[int, int], float]) -> dict[tuple[int, int], str]:
    """ABC/D by cumulative share of annual issue value (rulebook `abc_threshold_a/b`).
    D is for items with zero issues in the last 12 months — distinct from a genuine
    low-value-but-active C item."""
    threshold_a = get_rule("abc_threshold_a").value
    threshold_b = get_rule("abc_threshold_b").value
    result = {key: "D" for key in annual_value_by_key}
    active = {key: v for key, v in annual_value_by_key.items() if v > 0}
    total = sum(active.values())
    if total <= 0:
        return result
    cumulative = 0.0
    for rank, (key, value) in enumerate(sorted(active.items(), key=lambda kv: kv[1], reverse=True)):
        cumulative += value
        share = cumulative / total
        if rank == 0 or share <= threshold_a:
            # The top-ranked active item is always "A" even if it alone exceeds the
            # threshold (e.g. one item carrying 100% of a small catalog's value) —
            # the A bucket is never empty when there's at least one active item.
            result[key] = "A"
        elif share <= threshold_a + threshold_b:
            result[key] = "B"
        else:
            result[key] = "C"
    return result


def coverage_months_for_abc(abc_class: str) -> float:
    """Coverage period from the rulebook for an ABC/D class. D (no recent issues, hard to
    predict) falls back to the C rule — the longest, most conservative coverage period."""
    rule_id = {"A": "coverage_A", "B": "coverage_B", "C": "coverage_C", "D": "coverage_C"}.get(abc_class, "coverage_C")
    return get_rule(rule_id).value


@node("Agent 02", "Criticality")
def criticality(session: Session, pairs: list[ItemDepotPair]) -> dict[int, str]:
    item_ids = {p.item_id for p in pairs}
    items = session.query(Item).filter(Item.id.in_(item_ids)).all()
    crit_by_item = {item.id: item.criticality for item in items}
    record(rows_in=len(item_ids), rows_out=len(crit_by_item))
    return crit_by_item


@node("Agent 02", "Item profile")
def write_item_profiles(
    session: Session,
    pairs: list[ItemDepotPair],
    patterns: dict[tuple[int, int], str],
    crit_by_item: dict[int, str],
    items_by_id: dict[int, Item],
    abc_class_by_key: dict[tuple[int, int], str],
    annual_value_by_key: dict[tuple[int, int], float],
) -> list[ItemProfile]:
    profiles = []
    for pair in pairs:
        key = (pair.item_id, pair.depot_id)
        pattern = patterns.get(key, "new")
        crit = crit_by_item.get(pair.item_id, "essential")
        item = items_by_id[pair.item_id]
        abc_class = abc_class_by_key.get(key, "D")
        annual_value = annual_value_by_key.get(key, 0.0)
        existing = session.query(ItemProfile).filter_by(item_id=pair.item_id, depot_id=pair.depot_id).one_or_none()
        drivers = f"{item.category}, criticality={crit}"
        if existing:
            existing.pattern = pattern
            existing.demand_class = f"{pattern}/{crit}"
            existing.drivers = drivers
            existing.abc_class = abc_class
            existing.annual_issue_value = annual_value
            profiles.append(existing)
        else:
            profile = ItemProfile(
                item_id=pair.item_id, depot_id=pair.depot_id, pattern=pattern, demand_class=f"{pattern}/{crit}",
                drivers=drivers, abc_class=abc_class, annual_issue_value=annual_value,
            )
            session.add(profile)
            profiles.append(profile)
    session.commit()
    record(rows_in=len(pairs), rows_out=len(profiles))
    return profiles


def run(session: Session, pairs: list[ItemDepotPair], all_issues: list[Issue]) -> dict[tuple[int, int], DemandSeries]:
    grouped = clean_history(all_issues)
    values_by_pair = fill_stockout_gaps(session, grouped)
    patterns = classify_demand(values_by_pair)
    crit_by_item = criticality(session, pairs)

    item_ids = {p.item_id for p in pairs}
    items_by_id = {item.id: item for item in session.query(Item).filter(Item.id.in_(item_ids)).all()}
    annual_value_by_key = annual_issue_values(values_by_pair, items_by_id)
    abc_class_by_key = classify_abc(annual_value_by_key)
    write_item_profiles(session, pairs, patterns, crit_by_item, items_by_id, abc_class_by_key, annual_value_by_key)

    result: dict[tuple[int, int], DemandSeries] = {}
    for pair in pairs:
        key = (pair.item_id, pair.depot_id)
        values = values_by_pair.get(key, [])
        pattern = patterns.get(key, "new")
        result[key] = DemandSeries(pair=pair, values=values, pattern=pattern, demand_class=f"{pattern}/{crit_by_item.get(pair.item_id, 'essential')}")
    return result
