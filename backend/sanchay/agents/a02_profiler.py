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
from sanchay.models import Issue, Item, ItemProfile
from sanchay.node import node, record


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


@node("Agent 02", "Clean history")
def clean_history(issues: list[Issue]) -> dict[tuple[int, int], list[Issue]]:
    """Flags one-off and wrong entries; winsorizes them to the series median."""
    grouped = _group_issues(issues)
    fixed = 0
    for series in grouped.values():
        good = [i.qty for i in series if i.flag != "wrong_entry"]
        median = statistics.median(good) if good else 0.0
        for i in series:
            if i.flag == "wrong_entry":
                i.qty = median
                fixed += 1
    record(rows_in=len(issues), rows_out=len(issues), notes=f"winsorized {fixed} wrong_entry rows")
    return grouped


@node("Agent 02", "Fill stockout gaps")
def fill_stockout_gaps(grouped: dict[tuple[int, int], list[Issue]]) -> dict[tuple[int, int], list[float]]:
    """Demand hidden while stock was nil is imputed from the surrounding months."""
    result: dict[tuple[int, int], list[float]] = {}
    filled = 0
    for key, series in grouped.items():
        values = [i.qty for i in series]
        for idx, issue in enumerate(series):
            if issue.flag == "stockout_gap":
                neighbors = [v for j, v in enumerate(values) if j != idx and abs(j - idx) <= 3]
                if neighbors:
                    values[idx] = statistics.median(neighbors)
                    filled += 1
        result[key] = values
    record(rows_in=len(grouped), rows_out=len(result), notes=f"imputed {filled} stockout-gap rows")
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
) -> list[ItemProfile]:
    profiles = []
    for pair in pairs:
        key = (pair.item_id, pair.depot_id)
        pattern = patterns.get(key, "new")
        crit = crit_by_item.get(pair.item_id, "essential")
        item = items_by_id[pair.item_id]
        existing = session.query(ItemProfile).filter_by(item_id=pair.item_id, depot_id=pair.depot_id).one_or_none()
        drivers = f"{item.category}, criticality={crit}"
        if existing:
            existing.pattern = pattern
            existing.demand_class = f"{pattern}/{crit}"
            existing.drivers = drivers
            profiles.append(existing)
        else:
            profile = ItemProfile(item_id=pair.item_id, depot_id=pair.depot_id, pattern=pattern, demand_class=f"{pattern}/{crit}", drivers=drivers)
            session.add(profile)
            profiles.append(profile)
    session.commit()
    record(rows_in=len(pairs), rows_out=len(profiles))
    return profiles


def run(session: Session, pairs: list[ItemDepotPair], all_issues: list[Issue]) -> dict[tuple[int, int], DemandSeries]:
    grouped = clean_history(all_issues)
    values_by_pair = fill_stockout_gaps(grouped)
    patterns = classify_demand(values_by_pair)
    crit_by_item = criticality(session, pairs)

    item_ids = {p.item_id for p in pairs}
    items_by_id = {item.id: item for item in session.query(Item).filter(Item.id.in_(item_ids)).all()}
    write_item_profiles(session, pairs, patterns, crit_by_item, items_by_id)

    result: dict[tuple[int, int], DemandSeries] = {}
    for pair in pairs:
        key = (pair.item_id, pair.depot_id)
        values = values_by_pair.get(key, [])
        pattern = patterns.get(key, "new")
        result[key] = DemandSeries(pair=pair, values=values, pattern=pattern, demand_class=f"{pattern}/{crit_by_item.get(pair.item_id, 'essential')}")
    return result
