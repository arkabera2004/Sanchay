"""Pattern mix and monthly demand simulation (Board 5 S2.06-S2.08).

Steady/Seasonal: level x season x fleet x overhaul x shift, then a Poisson or
negative-binomial draw. Lumpy: Bernoulli issue probability x lognormal lot
size. New: borrows an analog pair's own simulated history, scaled.
"""

from __future__ import annotations

import datetime as dt
import random
from dataclasses import dataclass

PATTERN_COUNTS = {"Steady": 1420, "Seasonal": 760, "Lumpy": 540, "New": 120}
LEVEL_SHIFT_SHARE = 0.09


@dataclass
class PatternParams:
    pattern: str
    level: float = 0.0
    season_amp: float = 0.0
    drift_per_month: float = 0.0
    fleet_coef: float = 0.0
    overhaul_coef: float = 0.0
    lumpy_p: float = 0.0
    lumpy_lot_mu: float = 0.0
    lumpy_lot_sigma: float = 0.5
    lumpy_overhaul_linked: bool = False
    level_shift_pct: float = 0.0
    analog_key: tuple[str, str] | None = None
    new_ratio: float = 1.0


def assign_patterns(rng: random.Random, pairs: list, as_of: dt.date | None = None) -> None:
    """Mutates each pair's .pattern in place, 1420/760/540/120.

    A "New" pair is one with less than 6 months on the shelf, so its own
    stocked_since is pulled forward to match — otherwise it would carry a
    stocked_since from years ago with no real newness signal in the data."""
    pattern_pool = (
        ["Steady"] * PATTERN_COUNTS["Steady"]
        + ["Seasonal"] * PATTERN_COUNTS["Seasonal"]
        + ["Lumpy"] * PATTERN_COUNTS["Lumpy"]
        + ["New"] * PATTERN_COUNTS["New"]
    )
    rng.shuffle(pattern_pool)
    for pair, pattern in zip(pairs, pattern_pool, strict=True):
        pair.pattern = pattern
        if pattern == "New" and as_of is not None:
            pair.stocked_since = as_of - dt.timedelta(days=rng.randint(30, 150))


def _base_level(rng: random.Random, criticality: str) -> float:
    # Vital/safety items tend to move in larger volumes (brake gear, bearings).
    base = {"safety": (400, 1800), "vital": (200, 1200), "essential": (50, 600), "desirable": (10, 200)}
    lo, hi = base.get(criticality, (10, 200))
    return rng.uniform(lo, hi)


def assign_pattern_params(rng: random.Random, pairs: list, items_by_pl: dict) -> dict[tuple[str, str], PatternParams]:
    params: dict[tuple[str, str], PatternParams] = {}
    non_new = [p for p in pairs if p.pattern != "New"]
    shifted_keys = set(rng.sample([(p.pl_number, p.depot_code) for p in pairs], round(len(pairs) * LEVEL_SHIFT_SHARE)))

    for pair in non_new:
        key = (pair.pl_number, pair.depot_code)
        item = items_by_pl[pair.pl_number]
        level = _base_level(rng, item.criticality)
        shift = rng.uniform(-0.30, 0.40) if key in shifted_keys else 0.0

        if pair.pattern == "Steady":
            params[key] = PatternParams(
                pattern="Steady", level=level, season_amp=rng.uniform(0, 0.08),
                drift_per_month=rng.uniform(-0.01, 0.01), level_shift_pct=shift,
            )
        elif pair.pattern == "Seasonal":
            params[key] = PatternParams(
                pattern="Seasonal", level=level, season_amp=rng.uniform(0.2, 0.5),
                fleet_coef=rng.uniform(0.6, 1.0), overhaul_coef=rng.uniform(0.3, 0.8),
                level_shift_pct=shift,
            )
        else:  # Lumpy
            lot_mu = max(1.0, level / 8)
            params[key] = PatternParams(
                pattern="Lumpy", level=level, lumpy_p=rng.uniform(0.15, 0.45),
                lumpy_lot_mu=lot_mu, lumpy_lot_sigma=rng.uniform(0.3, 0.7),
                lumpy_overhaul_linked=rng.random() < 0.30, level_shift_pct=shift,
            )

    # New pairs borrow an analog: same family, any depot, already parametrised.
    by_family: dict[str, list[tuple[str, str]]] = {}
    for key in params:
        pl, _depot = key
        by_family.setdefault(items_by_pl[pl].family, []).append(key)

    for pair in pairs:
        if pair.pattern != "New":
            continue
        key = (pair.pl_number, pair.depot_code)
        family = items_by_pl[pair.pl_number].family
        candidates = by_family.get(family) or list(params.keys())
        analog_key = rng.choice(candidates)
        params[key] = PatternParams(pattern="New", analog_key=analog_key)

    return params


def _season_multiplier(month: dt.date, amp: float) -> float:
    return 1.0 + amp if month.month in (7, 8, 9) else 1.0


def _draw_count(rng: random.Random, mean: float) -> float:
    """Poisson for small means, else a negative-binomial-ish draw via Gaussian
    jitter (keeps variance above pure Poisson for larger counts, as real issue
    volumes tend to be over-dispersed)."""
    if mean <= 0:
        return 0.0
    if mean < 30:
        # Knuth's Poisson draw.
        l = 2.718281828 ** (-mean)
        k, p = 0, 1.0
        while p > l:
            k += 1
            p *= rng.random()
        return float(k - 1)
    return max(0.0, rng.gauss(mean, mean * 0.25))


def simulate_monthly_demand(
    pairs: list,
    params: dict[tuple[str, str], PatternParams],
    months: list[dt.date],
    rng: random.Random,
    fleet_ratio_by_depot_month: dict[tuple[str, dt.date], float],
    overhaul_ratio_by_depot_month: dict[tuple[str, dt.date], float],
) -> dict[tuple[str, str], list[float]]:
    series: dict[tuple[str, str], list[float]] = {}
    n = len(months)
    shift_start = n - 12

    def simulate_one(key: tuple[str, str], p: PatternParams) -> list[float]:
        _pl, depot = key
        values = []
        for i, month in enumerate(months):
            shift_mult = (1 + p.level_shift_pct) if i >= shift_start else 1.0
            if p.pattern == "Steady":
                level = p.level * (1 + p.drift_per_month * i)
                season = _season_multiplier(month, p.season_amp)
                mean = max(0.0, level * season * shift_mult)
                values.append(_draw_count(rng, mean))
            elif p.pattern == "Seasonal":
                season = 1 + p.season_amp * (1 if month.month in (7, 8, 9) else -0.3)
                fleet_r = fleet_ratio_by_depot_month.get((depot, month), 1.0)
                overhaul_r = overhaul_ratio_by_depot_month.get((depot, month), 1.0)
                mean = max(0.0, p.level * season * (1 + p.fleet_coef * (fleet_r - 1)) * (1 + p.overhaul_coef * (overhaul_r - 1)) * shift_mult)
                values.append(_draw_count(rng, mean))
            else:  # Lumpy
                overhaul_r = overhaul_ratio_by_depot_month.get((depot, month), 1.0)
                p_issue = p.lumpy_p * (1.3 if p.lumpy_overhaul_linked and overhaul_r > 1.2 else 1.0)
                p_issue = min(p_issue, 0.95)
                if rng.random() < p_issue:
                    lot = rng.lognormvariate(_safe_log(p.lumpy_lot_mu), p.lumpy_lot_sigma) * shift_mult
                    values.append(max(1.0, lot))
                else:
                    values.append(0.0)
        return values

    # Non-New first (New analogs must already exist).
    for pair in pairs:
        key = (pair.pl_number, pair.depot_code)
        p = params[key]
        if p.pattern == "New":
            continue
        series[key] = simulate_one(key, p)

    pairs_by_key = {(p.pl_number, p.depot_code): p for p in pairs}
    for pair in pairs:
        key = (pair.pl_number, pair.depot_code)
        p = params[key]
        if p.pattern != "New":
            continue
        analog_series = series.get(p.analog_key, [0.0] * len(months))
        ratio = rng.uniform(0.8, 1.2)
        p.new_ratio = ratio
        stocked_since = pairs_by_key[key].stocked_since
        series[key] = [v * ratio if month >= stocked_since else 0.0 for v, month in zip(analog_series, months, strict=True)]

    return series


def _safe_log(mu: float) -> float:
    import math

    return math.log(max(mu, 0.1))
