#!/usr/bin/env python3
"""Sanchay synthetic data generator (Board 5). Deterministic — seed 73.

Run with: python data/sanchay/generate.py [--out data/sanchay]
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import random
from pathlib import Path

from genlib.checks import run_self_checks, write_summary
from genlib.demand import assign_pattern_params, assign_patterns, simulate_monthly_demand
from genlib.entities import build_depots, build_item_depot_pairs, build_items, build_vendors
from genlib.fleet import build_fleet_holdings, build_overhaul_schedule
from genlib.ledger import build_udm_ledger, split_monthly_to_issues
from genlib.mess import add_units, inject_duplicates, inject_negative_corrections
from genlib.months import history_months
from genlib.planted import apply_final_overrides, apply_hero_udm_shift, inject_named_items, override_hero_series
from genlib.policy import write_policy_json
from genlib.stock import simulate_stock
from genlib.true_exceptions import calibrate_true_exceptions
from genlib.variants import write_variants

SEED = 73
AS_OF = dt.datetime(2026, 12, 7, 2, 10, tzinfo=dt.timezone(dt.timedelta(hours=5, minutes=30)))


def _write_csv(path: Path, rows: list[dict], fieldnames: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def write_depots(out: Path, depots) -> None:
    rows = [
        {"code": d.code, "name": d.name, "division": d.division, "kind": d.kind, "wagons_based": d.wagons_based}
        for d in depots
    ]
    _write_csv(out / "depots.csv", rows, ["code", "name", "division", "kind", "wagons_based"])


def write_vendors(out: Path, vendors) -> None:
    rows = [
        {
            "name": v.name, "vendor_group": v.vendor_group, "families": "|".join(v.families),
            "state": v.state, "mean_lead_time_days": v.mean_lead_time_days,
            "lead_time_spread_days": v.lead_time_spread_days, "late_share": v.late_share,
            "unreliable": v.unreliable,
        }
        for v in vendors
    ]
    _write_csv(
        out / "vendors.csv", rows,
        ["name", "vendor_group", "families", "state", "mean_lead_time_days", "lead_time_spread_days", "late_share", "unreliable"],
    )


def write_items(out: Path, items) -> None:
    rows = [
        {
            "pl_number": i.pl_number, "description": i.description, "family": i.family,
            "criticality": i.criticality, "unit": i.unit, "pack_size": i.pack_size,
            "unit_rate_rs": i.unit_rate_rs, "wagon_use": i.wagon_use, "vendor_group": i.vendor_group,
            "introduced_on": i.introduced_on.isoformat(),
        }
        for i in items
    ]
    _write_csv(
        out / "items.csv", rows,
        ["pl_number", "description", "family", "criticality", "unit", "pack_size", "unit_rate_rs", "wagon_use", "vendor_group", "introduced_on"],
    )


def write_fleet_and_overhaul(out: Path, fleet_rows: list[dict], overhaul_rows: list[dict]) -> None:
    _write_csv(out / "fleet_holdings.csv", fleet_rows, ["depot_code", "month", "wagons_based"])
    _write_csv(out / "overhaul_schedule.csv", overhaul_rows, ["depot_code", "month", "wagons_due"])


def _ratio_by_depot_month(rows: list[dict], value_key: str) -> dict[tuple[str, dt.date], float]:
    by_depot: dict[str, list[float]] = {}
    for r in rows:
        by_depot.setdefault(r["depot_code"], []).append(r[value_key])
    avg_by_depot = {d: (sum(v) / len(v) or 1) for d, v in by_depot.items()}
    return {
        (r["depot_code"], dt.date.fromisoformat(r["month"])): r[value_key] / avg_by_depot[r["depot_code"]]
        for r in rows
    }


def compute_aac_on_record(series: list[float]) -> float:
    """AAC as it was last set: 12x the mean of an OLDER slice of history (the
    first 24 of the 36 months) — deliberately not the most recent demand, so
    it can genuinely diverge from what the forecaster sees now."""
    older = series[:24] if len(series) >= 24 else series
    if not older:
        return 0.0
    return round(12 * (sum(older) / len(older)))


def write_item_depot(out: Path, pairs) -> None:
    rows = [
        {
            "pl_number": p.pl_number, "depot_code": p.depot_code, "stocked_since": p.stocked_since.isoformat(),
            "bin": p.bin, "pattern": p.pattern,
            "aac_on_record": p.aac_on_record, "aac_set_on": p.aac_set_on.isoformat() if p.aac_set_on else "",
        }
        for p in pairs
    ]
    _write_csv(out / "item_depot.csv", rows, ["pl_number", "depot_code", "stocked_since", "bin", "pattern", "aac_on_record", "aac_set_on"])


def write_orders_and_receipts(out: Path, sim) -> None:
    order_rows = [
        {
            "po_no": o.po_no, "pl_number": o.pl_number, "depot_code": o.depot_code, "vendor_name": o.vendor_name,
            "qty": round(o.qty), "ordered_on": o.ordered_on.isoformat(), "promised_on": o.promised_on.isoformat(),
            "due_on": o.due_on.isoformat(), "status": o.status,
        }
        for o in sim.orders
    ]
    _write_csv(
        out / "ireps_orders.csv", order_rows,
        ["po_no", "pl_number", "depot_code", "vendor_name", "qty", "ordered_on", "promised_on", "due_on", "status"],
    )
    _write_csv(out / "imms_receipts.csv", sim.receipts, ["po_no", "pl_number", "depot_code", "received_on", "qty"])


def write_stock_snapshots(out: Path, sim, months: list[dt.date]) -> None:
    monthend_rows = []
    for (pl, depot), values in sim.monthend.items():
        zero_days = sim.days_at_zero[(pl, depot)]
        for month, value, days_at_zero in zip(months, values, zero_days, strict=True):
            monthend_rows.append({
                "pl_number": pl, "depot_code": depot, "month": month.isoformat(),
                "on_hand": value, "days_at_zero": days_at_zero,
            })
    _write_csv(out / "imms_stock_monthend.csv", monthend_rows, ["pl_number", "depot_code", "month", "on_hand", "days_at_zero"])

    today_rows = [
        {"pl_number": pl, "depot_code": depot, "on_hand": value}
        for (pl, depot), value in sim.stock_today.items()
    ]
    _write_csv(out / "imms_stock_today.csv", today_rows, ["pl_number", "depot_code", "on_hand"])


def write_issues_and_ledger(out: Path, issue_rows: list[dict], udm_rows: list[dict]) -> None:
    _write_csv(out / "imms_issues.csv", issue_rows, ["pl_number", "depot_code", "date", "posted_on", "qty", "late_posting", "unit"])
    _write_csv(out / "udm_ledger.csv", udm_rows, ["pl_number", "depot_code", "date", "kind", "qty"])


def write_groundtruth(out: Path, sim, pairs) -> None:
    _write_csv(
        out / "groundtruth_events.csv", sim.groundtruth_events,
        ["pl_number", "depot_code", "month", "type", "lost_qty"],
    )
    pair_rows = [{"pl_number": p.pl_number, "depot_code": p.depot_code, "pattern": p.pattern} for p in pairs]
    _write_csv(out / "groundtruth_pairs.csv", pair_rows, ["pl_number", "depot_code", "pattern"])


PATTERN_PARAMS_FIELDS = [
    "pl_number", "depot_code", "pattern", "level", "season_amp", "drift_per_month", "fleet_coef", "overhaul_coef",
    "lumpy_p", "lumpy_lot_mu", "lumpy_lot_sigma", "lumpy_overhaul_linked", "level_shift_pct",
    "analog_pl", "analog_depot", "new_ratio",
]


def write_groundtruth_pattern_params(out: Path, pairs, params) -> None:
    """Eval-only: the exact Board 5 parameters each pair's demand was
    drawn from, so S4R.03's ceiling check can compute the noise-free
    expected demand a model could at best be measured against. Never
    read by the forecaster module itself (Board 6's "no groundtruth in
    the module" rule) - only eval/ceiling.py."""
    rows = []
    for pair in pairs:
        p = params[(pair.pl_number, pair.depot_code)]
        analog_pl, analog_depot = p.analog_key if p.analog_key else ("", "")
        rows.append({
            "pl_number": pair.pl_number, "depot_code": pair.depot_code, "pattern": p.pattern,
            "level": p.level, "season_amp": p.season_amp, "drift_per_month": p.drift_per_month,
            "fleet_coef": p.fleet_coef, "overhaul_coef": p.overhaul_coef,
            "lumpy_p": p.lumpy_p, "lumpy_lot_mu": p.lumpy_lot_mu, "lumpy_lot_sigma": p.lumpy_lot_sigma,
            "lumpy_overhaul_linked": p.lumpy_overhaul_linked, "level_shift_pct": p.level_shift_pct,
            "analog_pl": analog_pl, "analog_depot": analog_depot, "new_ratio": p.new_ratio,
        })
    _write_csv(out / "groundtruth_pattern_params.csv", rows, PATTERN_PARAMS_FIELDS)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="data/sanchay")
    args = parser.parse_args()
    out = Path(args.out)
    as_of_date = AS_OF.date()

    rng = random.Random(SEED)

    out.mkdir(parents=True, exist_ok=True)
    (out / "as_of.json").write_text(json.dumps({"as_of": AS_OF.isoformat(), "seed": SEED}, indent=2))

    depots = build_depots()
    vendors = build_vendors(rng)
    items = build_items(rng, as_of_date, vendors)
    items_by_pl = {i.pl_number: i for i in items}
    pairs = build_item_depot_pairs(rng, depots, items, as_of_date)

    fleet_rows = build_fleet_holdings(rng, depots, as_of_date)
    overhaul_rows = build_overhaul_schedule(rng, depots, as_of_date)
    fleet_ratio = _ratio_by_depot_month(fleet_rows, "wagons_based")
    overhaul_ratio = _ratio_by_depot_month(overhaul_rows, "wagons_due")

    months = history_months(as_of_date)
    assign_patterns(rng, pairs, as_of_date)

    pairs_by_key = {(p.pl_number, p.depot_code): p for p in pairs}
    inject_named_items(rng, items, items_by_pl, pairs, pairs_by_key, as_of_date)

    params = assign_pattern_params(rng, pairs, items_by_pl)
    series = simulate_monthly_demand(pairs, params, months, rng, fleet_ratio, overhaul_ratio)
    override_hero_series(rng, series, months)

    for pair in pairs:
        key = (pair.pl_number, pair.depot_code)
        pair.aac_on_record = compute_aac_on_record(series[key])
        pair.aac_set_on = as_of_date - dt.timedelta(days=rng.randint(60, 400))

    vendors_by_group: dict[str, list] = {}
    for v in vendors:
        vendors_by_group.setdefault(v.vendor_group, []).append(v)
    sim = simulate_stock(pairs, series, months, items_by_pl, vendors_by_group, rng)
    apply_final_overrides(series, sim, months)
    true_exception_targets = calibrate_true_exceptions(
        sim, pairs, items, vendors, params, fleet_ratio, overhaul_ratio, months, len(months) - 12,
        random.Random(SEED + 1),  # a separate stream, so this doesn't shift every later rng draw
    )

    patterns_by_key = {(p.pl_number, p.depot_code): p.pattern for p in pairs}
    issue_rows = split_monthly_to_issues(rng, series, patterns_by_key, months)
    add_units(rng, issue_rows, items_by_pl)
    issue_rows = inject_duplicates(rng, issue_rows)
    issue_rows = inject_negative_corrections(rng, issue_rows)
    udm_rows = build_udm_ledger(rng, series, months, as_of_date)
    apply_hero_udm_shift(udm_rows, as_of_date)

    write_depots(out, depots)
    write_vendors(out, vendors)
    write_items(out, items)
    write_item_depot(out, pairs)
    write_fleet_and_overhaul(out, fleet_rows, overhaul_rows)
    write_orders_and_receipts(out, sim)
    write_stock_snapshots(out, sim, months)
    write_groundtruth(out, sim, pairs)
    write_groundtruth_pattern_params(out, pairs, params)
    write_issues_and_ledger(out, issue_rows, udm_rows)
    write_policy_json(out / "policy.json")
    write_variants(out, as_of_date)

    counts = {
        "depots": len(depots), "vendors": len(vendors), "items": len(items), "item_depot pairs": len(pairs),
        "fleet_holdings": len(fleet_rows), "overhaul_schedule": len(overhaul_rows),
        "ireps_orders": len(sim.orders), "imms_receipts": len(sim.receipts),
        "groundtruth_events": len(sim.groundtruth_events),
        "imms_issues": len(issue_rows), "udm_ledger": len(udm_rows),
    }
    check_lines = run_self_checks(
        depots, vendors, items, pairs, sim, series, months, issue_rows, udm_rows,
        params=params, fleet_ratio=fleet_ratio, overhaul_ratio=overhaul_ratio, true_exception_targets=true_exception_targets,
    )
    write_summary(out, check_lines, counts)

    for name, n in counts.items():
        print(f"{name}={n}")
    print(f"groundtruth share: {100 * len(sim.groundtruth_events) / (len(pairs) * len(months)):.2f}% of pair-months")
    for line in check_lines:
        print(line)


if __name__ == "__main__":
    main()
