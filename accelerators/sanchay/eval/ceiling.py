"""S4R.03: the oracle/ceiling check. Computes each pair's noise-free
expected demand straight from the Board 5 generator's own formula
(level x season x fleet x overhaul x shift; Lumpy: p x mean lot; New:
its analog's own oracle x new_ratio) and `groundtruth_pattern_params.csv`,
then scores it the same way run_accuracy.py scores a model - this is
the best any model could do on this data's own stochastic noise.
Eval-only: the forecaster module never reads groundtruth (Board 6).
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import math
import random
from pathlib import Path

from wayam_sanchay.cleaning import build_monthly_totals, dedupe_issues, monthly_series_for_range

from accelerators.sanchay.eval.accuracy import score_pairs

MONSOON_MONTHS = (7, 8, 9)
ROOT = Path(__file__).resolve().parents[3]
DATA_DIR = ROOT / "data" / "sanchay"
OUT_DIR = ROOT / "docs" / "sanchay" / "stages"
AS_OF = dt.date(2026, 12, 7)
HISTORY_MONTHS = 36
SEED = 73


def _history_months(as_of: dt.date, n: int = HISTORY_MONTHS) -> list[dt.date]:
    start = dt.date(as_of.year, as_of.month, 1)
    total = start.year * 12 + (start.month - 1)
    return [dt.date((total - k) // 12, (total - k) % 12 + 1, 1) for k in range(n, 0, -1)]


def _ratio_by_depot_month(rows: list[dict], value_key: str) -> dict[tuple[str, dt.date], float]:
    """Same definition generate.py itself uses: each month's value over
    that depot's own average across the full history."""
    by_depot: dict[str, list[float]] = {}
    for r in rows:
        by_depot.setdefault(r["depot_code"], []).append(float(r[value_key]))
    avg_by_depot = {d: (sum(v) / len(v) or 1) for d, v in by_depot.items()}
    return {(r["depot_code"], dt.date.fromisoformat(r["month"])): float(r[value_key]) / avg_by_depot[r["depot_code"]] for r in rows}


def load_fleet_overhaul_ratios(data_dir: Path) -> tuple[dict, dict]:
    with (data_dir / "fleet_holdings.csv").open(newline="") as f:
        fleet_rows = list(csv.DictReader(f))
    with (data_dir / "overhaul_schedule.csv").open(newline="") as f:
        overhaul_rows = list(csv.DictReader(f))
    return _ratio_by_depot_month(fleet_rows, "wagons_based"), _ratio_by_depot_month(overhaul_rows, "wagons_due")


def load_pattern_params(data_dir: Path) -> dict[tuple[str, str], dict]:
    with (data_dir / "groundtruth_pattern_params.csv").open(newline="") as f:
        return {(r["pl_number"], r["depot_code"]): r for r in csv.DictReader(f)}


def load_stocked_since(data_dir: Path) -> dict[tuple[str, str], dt.date]:
    with (data_dir / "item_depot.csv").open(newline="") as f:
        return {(r["pl_number"], r["depot_code"]): dt.date.fromisoformat(r["stocked_since"]) for r in csv.DictReader(f)}


def _lognormal_mean(mu: float, sigma: float) -> float:
    return mu * math.exp(sigma**2 / 2) if mu > 0 else 0.0


def oracle_series(
    key: tuple[str, str], months: list[dt.date], params_by_key: dict[tuple[str, str], dict],
    fleet_ratio: dict, overhaul_ratio: dict, stocked_since_by_key: dict, shift_start: int,
    _depth: int = 0,
) -> list[float]:
    """The pair's noise-free expected demand, month by month - the mean
    the generator's own Poisson/NB/lognormal/Bernoulli draw was taken
    around, not a simulated draw itself."""
    p = params_by_key[key]
    pattern, depot = p["pattern"], key[1]
    level, season_amp, drift = float(p["level"]), float(p["season_amp"]), float(p["drift_per_month"])
    fleet_coef, overhaul_coef = float(p["fleet_coef"]), float(p["overhaul_coef"])
    lumpy_p, lumpy_lot_mu, lumpy_lot_sigma = float(p["lumpy_p"]), float(p["lumpy_lot_mu"]), float(p["lumpy_lot_sigma"])
    lumpy_overhaul_linked = p["lumpy_overhaul_linked"] == "True"
    level_shift_pct, new_ratio = float(p["level_shift_pct"]), float(p["new_ratio"])
    analog_key = (p["analog_pl"], p["analog_depot"]) if p["analog_pl"] else None

    if pattern == "New":
        if analog_key is None or analog_key not in params_by_key or _depth > 5:
            return [0.0] * len(months)
        analog_values = oracle_series(analog_key, months, params_by_key, fleet_ratio, overhaul_ratio, stocked_since_by_key, shift_start, _depth + 1)
        stocked_since = stocked_since_by_key.get(key)
        return [v * new_ratio if (stocked_since is None or m >= stocked_since) else 0.0 for v, m in zip(analog_values, months, strict=True)]

    values = []
    for i, month in enumerate(months):
        shift_mult = (1 + level_shift_pct) if i >= shift_start else 1.0
        if pattern == "Steady":
            lvl = level * (1 + drift * i)
            season = 1.0 + season_amp if month.month in MONSOON_MONTHS else 1.0
            values.append(max(0.0, lvl * season * shift_mult))
        elif pattern == "Seasonal":
            season = 1 + season_amp * (1 if month.month in MONSOON_MONTHS else -0.3)
            fleet_r = fleet_ratio.get((depot, month), 1.0)
            overhaul_r = overhaul_ratio.get((depot, month), 1.0)
            values.append(max(0.0, level * season * (1 + fleet_coef * (fleet_r - 1)) * (1 + overhaul_coef * (overhaul_r - 1)) * shift_mult))
        else:  # Lumpy
            overhaul_r = overhaul_ratio.get((depot, month), 1.0)
            p_issue = min(lumpy_p * (1.3 if lumpy_overhaul_linked and overhaul_r > 1.2 else 1.0), 0.95)
            values.append(p_issue * _lognormal_mean(lumpy_lot_mu, lumpy_lot_sigma) * shift_mult)
    return values


def _quarterly_totals(months: list[dt.date], actual: list[float], oracle: list[float]) -> list[dict]:
    rows = [{"month": m, "actual": a, "forecast": o, "q10": o, "q90": o, "aac_baseline": 0.0} for m, a, o in zip(months, actual, oracle, strict=True)]
    quarters = []
    for i in range(0, len(rows) - 2, 3):
        chunk = rows[i : i + 3]
        if len(chunk) < 3:
            break
        quarters.append({
            "actual": sum(r["actual"] for r in chunk), "forecast": sum(r["forecast"] for r in chunk),
            "q10": sum(r["q10"] for r in chunk), "q90": sum(r["q90"] for r in chunk), "aac_baseline": 0.0,
        })
    return quarters


def run(sample_per_pattern: int | None) -> dict:
    months = _history_months(AS_OF)
    backtest_window = months[-12:]
    shift_start = len(months) - 12

    params_by_key = load_pattern_params(DATA_DIR)
    fleet_ratio, overhaul_ratio = load_fleet_overhaul_ratios(DATA_DIR)
    stocked_since_by_key = load_stocked_since(DATA_DIR)

    with (DATA_DIR / "imms_issues.csv").open(newline="") as f:
        deduped, _ = dedupe_issues(list(csv.DictReader(f)))
    totals = build_monthly_totals(deduped)

    keys = list(params_by_key.keys())
    if sample_per_pattern is not None:
        rng = random.Random(SEED)
        by_pattern: dict[str, list[tuple[str, str]]] = {}
        for key in keys:
            by_pattern.setdefault(params_by_key[key]["pattern"], []).append(key)
        keys = []
        for group in by_pattern.values():
            rng.shuffle(group)
            keys.extend(group[:sample_per_pattern])

    scored_pairs = []
    for key in keys:
        pattern = params_by_key[key]["pattern"]
        real_series = monthly_series_for_range(totals.get(key, {}), months)
        oracle = oracle_series(key, months, params_by_key, fleet_ratio, overhaul_ratio, stocked_since_by_key, shift_start)

        real_window, oracle_window = real_series[-12:], oracle[-12:]
        real_months_count = sum(1 for v in real_window if v > 0)
        if pattern == "Lumpy":
            rows = _quarterly_totals(backtest_window, real_window, oracle_window)
        else:
            rows = [{"actual": a, "forecast": o, "q10": o, "q90": o, "aac_baseline": 0.0} for a, o in zip(real_window, oracle_window, strict=True)]
        scored_pairs.append({"pattern": pattern, "rows": rows, "real_months": real_months_count})

    return score_pairs(scored_pairs)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--sample-per-pattern", type=int, default=40)
    parser.add_argument("--full", action="store_true")
    args = parser.parse_args()

    result = run(None if args.full else args.sample_per_pattern)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    label = "full" if args.full else f"sample{args.sample_per_pattern}"
    (OUT_DIR / f"ceiling-{label}.json").write_text(json.dumps(result, indent=2, default=str))

    lines = ["| pattern | n | ceiling accuracy |", "|---|---|---|"]
    for pattern, entry in result["by_pattern"].items():
        lines.append(f"| {pattern} | {entry['n']} | {entry['pooled_accuracy']:.3f} |")
    lines.append(f"| **Overall** | {result['overall']['n']} | **{result['overall']['pooled_accuracy']:.3f}** |")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
