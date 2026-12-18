"""Pattern labelling (Syntetos-Boylan) and level-shift detection (Board 3,
Stage 3 S3.07-S3.08).

Neither `statsmodels` (for STL) nor `ruptures` (for PELT) are allowed new
dependencies (Section 0.5 permits only lightgbm/shap) — seasonal strength is
computed from a hand-rolled moving-average decomposition (the same formula
STL-based "seasonal strength" uses: 1 - Var(residual)/Var(seasonal+residual),
Hyndman & Athanasopoulos), and the level shift is a plain two-window mean
comparison rather than PELT change-point search. See docs/sanchay/DECISIONS.md.
"""

from __future__ import annotations

from collections import defaultdict

SEASON_LENGTH = 12
LUMPY_ADI_THRESHOLD = 1.32
LUMPY_CV2_THRESHOLD = 0.49
SEASONAL_STRENGTH_THRESHOLD = 0.40
NEW_ITEM_MIN_MONTHS = 6


def compute_adi_cv2(series: list[float]) -> tuple[float, float]:
    """Average Demand Interval and squared coefficient of variation, both
    computed over the non-zero periods only (Syntetos & Boylan)."""
    nonzero = [v for v in series if v > 0]
    if not nonzero:
        return float("inf"), 0.0
    adi = len(series) / len(nonzero)
    mean = sum(nonzero) / len(nonzero)
    if mean == 0:
        return adi, 0.0
    variance = sum((v - mean) ** 2 for v in nonzero) / len(nonzero)
    cv2 = variance / (mean**2)
    return adi, cv2


def _variance(values: list[float]) -> float:
    if not values:
        return 0.0
    mean = sum(values) / len(values)
    return sum((v - mean) ** 2 for v in values) / len(values)


def seasonal_strength(series: list[float], season_length: int = SEASON_LENGTH) -> float:
    """Adjusted eta-squared (bias-corrected 1 - Var(residual)/Var(seasonal
    + residual)) from a centred moving-average trend + per-month-of-cycle
    seasonal average, the same quantity STL-based "seasonal strength" uses.
    The adjustment (the standard adjusted-R^2 correction for estimating
    `season_length` free seasonal means from a short series) matters here:
    with only 2-3 full cycles of history, the raw ratio is inflated for
    pure noise since each seasonal mean is fit from just 2-3 points."""
    n = len(series)
    half = season_length // 2
    if n < season_length * 2:
        return 0.0

    trend: list[float | None] = [None] * n
    for i in range(half, n - half):
        window = series[i - half : i + half + 1]
        trend[i] = sum(window) / len(window)

    by_position: dict[int, list[float]] = defaultdict(list)
    for i, t in enumerate(trend):
        if t is not None:
            by_position[i % season_length].append(series[i] - t)
    seasonal_avg = {pos: sum(vals) / len(vals) for pos, vals in by_position.items()}

    idx = [i for i in range(n) if trend[i] is not None]
    residual = [series[i] - trend[i] - seasonal_avg[i % season_length] for i in idx]
    seasonal_plus_residual = [seasonal_avg[i % season_length] + residual[k] for k, i in enumerate(idx)]

    var_sr = _variance(seasonal_plus_residual)
    if var_sr == 0:
        return 0.0
    eta2 = 1 - _variance(residual) / var_sr

    nobs, p = len(idx), len(seasonal_avg)
    if nobs - p - 1 <= 0:
        return max(0.0, eta2)
    adjusted = 1 - (1 - eta2) * (nobs - 1) / (nobs - p - 1)
    return max(0.0, adjusted)


def months_of_history(series: list[float]) -> int:
    """How many trailing months have any recorded issue, counting from the
    first month with demand — a short span (a recent first appearance) is
    the real "New item" signal, not a stocked_since date on its own."""
    nonzero = [i for i, v in enumerate(series) if v > 0]
    if not nonzero:
        return 0
    return len(series) - nonzero[0]


def classify_pattern(series: list[float], months_with_any_history: int | None = None) -> tuple[str, float, float, float]:
    """Returns (label, adi, cv2, seasonal_strength_value).

    `months_with_any_history` may be passed explicitly (e.g. from a known
    stocked_since); otherwise it's derived from the series itself."""
    history = months_of_history(series) if months_with_any_history is None else months_with_any_history
    if history < NEW_ITEM_MIN_MONTHS:
        return "New", 0.0, 0.0, 0.0

    adi, cv2 = compute_adi_cv2(series)
    if adi > LUMPY_ADI_THRESHOLD or cv2 > LUMPY_CV2_THRESHOLD:
        return "Lumpy", adi, cv2, 0.0

    strength = seasonal_strength(series)
    if strength > SEASONAL_STRENGTH_THRESHOLD:
        return "Seasonal", adi, cv2, strength
    return "Steady", adi, cv2, strength
