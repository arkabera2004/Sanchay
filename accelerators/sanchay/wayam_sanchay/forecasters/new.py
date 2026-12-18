"""New forecaster (Board 4 S4.04): weighted analog borrowing. A New item
has too little of its own history to fit anything to, so it borrows the
shape of similar, already-established items' demand - "similar" by
TF-IDF cosine similarity over each item's own description/family text
(scikit-learn, Board 1's stack), not by a fixed lookup table.
"""

from __future__ import annotations

import datetime as dt

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from wayam_sanchay.models import ForecastResult, next_months

TOP_K_ANALOGS = 5


def _mean_nonzero(series: list[float]) -> float:
    nonzero = [v for v in series if v > 0]
    return sum(nonzero) / len(nonzero) if nonzero else 0.0


def top_analogs(item_text: str, candidates: dict[str, str], k: int = TOP_K_ANALOGS) -> list[tuple[str, float]]:
    """The `k` candidate keys most similar to `item_text` by TF-IDF cosine
    similarity, as (key, similarity), highest first - similarity <= 0
    candidates are dropped."""
    keys = list(candidates.keys())
    if not keys:
        return []
    vectorizer = TfidfVectorizer()
    tfidf = vectorizer.fit_transform([item_text, *[candidates[key] for key in keys]])
    similarities = cosine_similarity(tfidf[0:1], tfidf[1:])[0]
    ranked = sorted(zip(keys, similarities, strict=True), key=lambda pair: -pair[1])
    return [(key, float(sim)) for key, sim in ranked[:k] if sim > 0]


def forecast_new(
    series: list[float],
    months: list[dt.date],
    horizon: int,
    item_text: str,
    candidate_texts: dict[str, str],
    candidate_series: dict[str, list[float]],
) -> ForecastResult:
    """Blends the top analogs' own monthly shape (each rescaled to this
    item's own observed level), weighted by similarity, then forecasts
    the horizon as that blended shape's own trailing-12-month average."""
    analogs = top_analogs(item_text, candidate_texts)
    own_level = _mean_nonzero(series)

    n = len(months)
    blended = [0.0] * n
    weight_total = 0.0
    for key, similarity in analogs:
        analog_series = candidate_series.get(key)
        if not analog_series:
            continue
        analog_level = _mean_nonzero(analog_series)
        scale = (own_level / analog_level) if analog_level > 0 else 1.0
        for i in range(n):
            blended[i] += similarity * analog_series[i] * scale
        weight_total += similarity

    if weight_total > 0:
        blended = [v / weight_total for v in blended]
    else:
        blended = [own_level] * n  # no usable analog - flat at the item's own observed level

    recent = blended[-12:] if n >= 12 else blended
    point = sum(recent) / len(recent) if recent else 0.0

    # A New item has no real history of its own to size a spread from, so
    # the quantile band is a wide, fixed multiplier rather than fitted -
    # S4.11 caps New at "Medium" confidence regardless, which is the real
    # signal consumers should read, not this width.
    return ForecastResult(
        model=f"analog-borrowing ({len(analogs)} analogs)",
        horizon_months=next_months(months, horizon),
        q10=[point * 0.5] * horizon,
        q50=[point] * horizon,
        q90=[point * 1.8] * horizon,
        drivers=dict(analogs),
    )
