"""Lumpy forecaster (Board 4 S4.03): Croston's method with the
Syntetos-Boylan correction (SBC) for its known bias, and TSB (Teunter,
Syntetos & Babai 2011) as the primary model - TSB updates its demand
probability every period rather than only at demand epochs, which
handles an item's demand tapering off (not just how often it occurs)
better than Croston does. Both are hand-rolled: neither is in
statsmodels (Section 0.5's allowed stack doesn't cover intermittent-
demand methods).
"""

from __future__ import annotations

import datetime as dt

from wayam_sanchay.backtest import wape
from wayam_sanchay.confidence import backtest_residuals, split_conformal_range
from wayam_sanchay.models import ForecastResult, next_months

BACKTEST_ORIGINS = 12
BACKTEST_MIN_TRAIN = 24
CROSTON_ALPHA = 0.1
TSB_ALPHA = 0.1
TSB_BETA = 0.1


def croston_sbc(series: list[float], alpha: float = CROSTON_ALPHA) -> float:
    """Croston's method (SES on demand sizes and inter-demand intervals,
    forecast = size/interval) with the Syntetos-Boylan bias correction
    (x(1 - alpha/2))."""
    nonzero_idx = [i for i, v in enumerate(series) if v > 0]
    if not nonzero_idx:
        return 0.0
    sizes = [series[i] for i in nonzero_idx]
    intervals = [nonzero_idx[0] + 1] + [nonzero_idx[i] - nonzero_idx[i - 1] for i in range(1, len(nonzero_idx))]
    size_estimate, interval_estimate = sizes[0], intervals[0]
    for size, interval in zip(sizes[1:], intervals[1:], strict=True):
        size_estimate = alpha * size + (1 - alpha) * size_estimate
        interval_estimate = alpha * interval + (1 - alpha) * interval_estimate
    return (size_estimate / interval_estimate) * (1 - alpha / 2)


def tsb(series: list[float], alpha: float = TSB_ALPHA, beta: float = TSB_BETA) -> float:
    """TSB: a per-period demand-occurrence probability (updated every
    period) times a demand-size SES (updated only when demand occurs);
    forecast = probability x size."""
    occurred = series[0] > 0
    probability = 1.0 if occurred else 0.0
    size_estimate = series[0] if occurred else 0.0
    for value in series[1:]:
        occurred = value > 0
        probability = beta * occurred + (1 - beta) * probability
        if occurred:
            size_estimate = alpha * value + (1 - alpha) * size_estimate
    return probability * size_estimate


def _quarterly_totals(rows: list[dict]) -> list[dict]:
    """Non-overlapping 3-month totals of {actual, forecast} rows (Board
    4: Lumpy's own backtest is scored on 3-month totals, not single
    months)."""
    totals = []
    for i in range(0, len(rows) - 2, 3):
        chunk = rows[i : i + 3]
        if len(chunk) < 3:
            break
        totals.append({"actual": sum(r["actual"] for r in chunk), "forecast": sum(r["forecast"] for r in chunk)})
    return totals


def choose_method(series: list[float], n_origins: int = BACKTEST_ORIGINS, min_train: int = BACKTEST_MIN_TRAIN) -> dict:
    """Backtests Croston-SBC and TSB on the same rolling origins,
    3-month totals, and returns whichever scores lower WAPE plus both
    scores (Board 4: "the better backtest wins per pair")."""
    n = len(series)
    croston_rows, tsb_rows = [], []
    for origin in range(max(min_train, n - n_origins), n):
        train = series[:origin]
        croston_rows.append({"actual": series[origin], "forecast": croston_sbc(train)})
        tsb_rows.append({"actual": series[origin], "forecast": tsb(train)})

    croston_quarters, tsb_quarters = _quarterly_totals(croston_rows), _quarterly_totals(tsb_rows)
    croston_wape = wape([r["actual"] for r in croston_quarters], [r["forecast"] for r in croston_quarters]) if croston_quarters else 1.0
    tsb_wape = wape([r["actual"] for r in tsb_quarters], [r["forecast"] for r in tsb_quarters]) if tsb_quarters else 1.0

    winner = "croston_sbc" if croston_wape < tsb_wape else "tsb"
    return {"winner": winner, "croston_wape": croston_wape, "tsb_wape": tsb_wape}


def forecast_lumpy(series: list[float], months: list[dt.date], horizon: int = 12) -> ForecastResult:
    """A flat per-period rate for the whole horizon from whichever of
    Croston-SBC or TSB won this pair's own backtest, with a
    split-conformal range from that same winner's backtest residuals
    (Board 4 S4R.17), widening by sqrt(months ahead) - Lumpy demand
    doesn't have a month-to-month shape to forecast, just a rate and a
    spread."""
    scores = choose_method(series)
    method = croston_sbc if scores["winner"] == "croston_sbc" else tsb
    point = method(series)
    residuals = backtest_residuals(series, method)

    q10_list, q50_list, q90_list = [], [], []
    for k in range(1, horizon + 1):
        lo, hi = split_conformal_range(residuals, point, months_ahead=k)
        q10_list.append(lo)
        q50_list.append(point)
        q90_list.append(hi)

    nonzero = [v for v in series if v > 0]
    cv2 = (sum((v - sum(nonzero) / len(nonzero)) ** 2 for v in nonzero) / len(nonzero)) / (sum(nonzero) / len(nonzero)) ** 2 if nonzero else 0.0

    return ForecastResult(
        model="Croston-SBC" if scores["winner"] == "croston_sbc" else "TSB",
        horizon_months=next_months(months, horizon),
        q10=q10_list,
        q50=q50_list,
        q90=q90_list,
        drivers={"cv2": cv2, "croston_wape": scores["croston_wape"], "tsb_wape": scores["tsb_wape"]},
    )
