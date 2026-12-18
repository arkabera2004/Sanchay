"""New forecaster (Board 4 S4.04, reworked S4R.18): weighted analog
borrowing, same depot only. A New item has too little of its own
history to fit anything to, so it borrows the shape of a similar,
already-established item at the *same depot* - similarity = wagon use
match (0.4) + same depot-and-fleet-family (0.3) + same vendor group
(0.15) + TF-IDF cosine similarity over description/family text (0.15).
"""

from __future__ import annotations

import datetime as dt

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from wayam_sanchay.models import ForecastResult, next_months

TOP_K_ANALOGS = 5
WAGON_USE_WEIGHT = 0.4
FLEET_WEIGHT = 0.3
VENDOR_WEIGHT = 0.15
TFIDF_WEIGHT = 0.15


def _mean_nonzero(series: list[float]) -> float:
    nonzero = [v for v in series if v > 0]
    return sum(nonzero) / len(nonzero) if nonzero else 0.0


def _first_real_value(series: list[float]) -> float:
    return next((v for v in series if v > 0), 0.0)


def weighted_similarity(item_meta: dict, candidate_meta: dict, tfidf_similarity: float) -> float:
    """Board 4's weighted formula. 0.0 whenever the candidate isn't at
    the item's own depot - same depot is a hard requirement, not just
    one weighted component."""
    if item_meta["depot"] != candidate_meta["depot"]:
        return 0.0
    wagon_use = 1.0 if item_meta["wagon_use"] == candidate_meta["wagon_use"] else 0.0
    fleet = 1.0 if item_meta["family"] == candidate_meta["family"] else 0.0
    vendor = 1.0 if item_meta["vendor_group"] == candidate_meta["vendor_group"] else 0.0
    return WAGON_USE_WEIGHT * wagon_use + FLEET_WEIGHT * fleet + VENDOR_WEIGHT * vendor + TFIDF_WEIGHT * tfidf_similarity


def top_analogs(
    item_text: str, item_meta: dict, candidate_texts: dict[str, str], candidate_meta: dict[str, dict], k: int = TOP_K_ANALOGS,
) -> list[tuple[str, float]]:
    """The `k` same-depot candidates with the highest Board 4 weighted
    similarity, as (key, similarity), highest first - similarity <= 0
    candidates (including every other-depot one) are dropped."""
    keys = [key for key in candidate_texts if candidate_meta.get(key, {}).get("depot") == item_meta["depot"]]
    if not keys:
        return []
    vectorizer = TfidfVectorizer()
    tfidf = vectorizer.fit_transform([item_text, *[candidate_texts[key] for key in keys]])
    tfidf_similarities = cosine_similarity(tfidf[0:1], tfidf[1:])[0]

    scored = [
        (key, weighted_similarity(item_meta, candidate_meta[key], float(tfidf_sim)))
        for key, tfidf_sim in zip(keys, tfidf_similarities, strict=True)
    ]
    ranked = sorted(scored, key=lambda pair: -pair[1])
    return [(key, sim) for key, sim in ranked[:k] if sim > 0]


def forecast_new(
    series: list[float],
    months: list[dt.date],
    horizon: int,
    item_text: str,
    item_meta: dict,
    candidate_texts: dict[str, str],
    candidate_meta: dict[str, dict],
    candidate_series: dict[str, list[float]],
) -> ForecastResult:
    """Blends the top same-depot analogs' own monthly shape (each
    rescaled by the ratio of the two items' own first real month's
    value, falling back to a mean-level ratio if either has none),
    weighted by similarity, then forecasts the horizon as that blended
    shape's own trailing-12-month average."""
    analogs = top_analogs(item_text, item_meta, candidate_texts, candidate_meta)
    own_first, own_level = _first_real_value(series), _mean_nonzero(series)

    n = len(months)
    blended = [0.0] * n
    weight_total = 0.0
    for key, similarity in analogs:
        analog_series = candidate_series.get(key)
        if not analog_series:
            continue
        analog_first, analog_level = _first_real_value(analog_series), _mean_nonzero(analog_series)
        if own_first > 0 and analog_first > 0:
            scale = own_first / analog_first
        else:
            scale = (own_level / analog_level) if analog_level > 0 else 1.0
        for i in range(n):
            blended[i] += similarity * analog_series[i] * scale
        weight_total += similarity

    if weight_total > 0:
        blended = [v / weight_total for v in blended]
    else:
        blended = [own_level] * n  # no usable same-depot analog - flat at the item's own observed level

    recent = blended[-12:] if n >= 12 else blended
    point = sum(recent) / len(recent) if recent else 0.0

    # A New item has no real history of its own to size a spread from, so
    # the quantile band is a wide, fixed multiplier rather than fitted -
    # S4.11 caps New at "Medium" confidence regardless, which is the real
    # signal consumers should read, not this width.
    return ForecastResult(
        model=f"analog-borrowing ({len(analogs)} same-depot analogs)",
        horizon_months=next_months(months, horizon),
        q10=[point * 0.5] * horizon,
        q50=[point] * horizon,
        q90=[point * 1.8] * horizon,
        drivers=dict(analogs),
    )
