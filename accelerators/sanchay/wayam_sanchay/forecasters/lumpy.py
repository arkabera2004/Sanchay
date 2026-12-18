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
import math

from wayam_sanchay.models import ForecastResult, next_months

CROSTON_ALPHA = 0.1
TSB_ALPHA = 0.1
TSB_BETA = 0.1
QUANTILE_Z = 1.2816  # the 10th/90th percentile of a standard normal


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


def forecast_lumpy(series: list[float], months: list[dt.date], horizon: int = 12) -> ForecastResult:
    """A flat per-period rate (TSB) for the whole horizon, with quantiles
    from a lognormal approximation around that rate using the series' own
    coefficient of variation - Lumpy demand doesn't have a month-to-month
    shape to forecast, just a rate and a spread."""
    point = tsb(series)
    nonzero = [v for v in series if v > 0]
    cv2 = (sum((v - sum(nonzero) / len(nonzero)) ** 2 for v in nonzero) / len(nonzero)) / (sum(nonzero) / len(nonzero)) ** 2 if nonzero else 0.0
    sigma = math.sqrt(math.log1p(max(cv2, 0.0)))

    q50 = point
    q10 = point * math.exp(-QUANTILE_Z * sigma)
    q90 = point * math.exp(QUANTILE_Z * sigma)

    return ForecastResult(
        model="TSB",
        horizon_months=next_months(months, horizon),
        q10=[q10] * horizon,
        q50=[q50] * horizon,
        q90=[q90] * horizon,
        drivers={"croston_sbc": croston_sbc(series), "tsb": point, "cv2": cv2},
    )
