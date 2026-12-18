"""Agent 03 — Forecaster. Eight nodes (Section 3.2).

Decision nodes (Enough history?, Steady demand?) partition the batch;
compute nodes run once per partition, batched through statsforecast
rather than once per item-depot pair.
"""

from __future__ import annotations

import datetime as dt
import statistics
from dataclasses import dataclass

import pandas as pd
from sqlalchemy.orm import Session
from statsforecast import StatsForecast
from statsforecast.models import ADIDA, TSB, AutoETS, CrostonClassic, SeasonalNaive

from sanchay.agents.a02_profiler import DemandSeries
from sanchay.models import Forecast, Item
from sanchay.node import node, record

MIN_HISTORY_MONTHS = 12
BACKTEST_HOLDOUT = 12
Z80 = 1.2816
SEASON_LENGTH = 12
MASE_LOW_CONFIDENCE_THRESHOLD = 1.0

# Round 4 R6: SeasonalNaive/AutoETS/ADIDA compete for every series with enough
# history; CrostonClassic/TSB only join for lumpy (intermittent) ones.
BASELINE_MODELS = [("SeasonalNaive", SeasonalNaive(season_length=SEASON_LENGTH)), ("AutoETS", AutoETS(season_length=SEASON_LENGTH)), ("ADIDA", ADIDA())]
INTERMITTENT_ONLY_MODELS = [("CrostonClassic", CrostonClassic()), ("TSB", TSB(alpha_d=0.2, alpha_p=0.2))]


FORECAST_HORIZON_MONTHS = 12


@dataclass
class MonthlyForecast:
    month: dt.date
    p50: float
    p10: float
    p90: float


@dataclass
class ForecastResult:
    key: tuple[int, int]
    model: str
    p50: float
    p10: float
    p90: float
    backtest_error: float
    confidence: str
    candidate_scores: dict = None  # {model_name: {"mase": float | None, "wape": float}}
    monthly: list = None  # list[MonthlyForecast], 12 months (Round 4 R7)

    def __post_init__(self):
        if self.candidate_scores is None:
            self.candidate_scores = {}
        if self.monthly is None:
            self.monthly = [MonthlyForecast(month=dt.date.today(), p50=self.p50, p10=self.p10, p90=self.p90)] * FORECAST_HORIZON_MONTHS

    @property
    def proposed_aac(self) -> float:
        """Sum of the 12 monthly p50s — replaces a flat p50*12, so seasonality
        in the forecast actually shows up in the annual total (Round 4 R7)."""
        return sum(m.p50 for m in self.monthly)


def _uid(key: tuple[int, int]) -> str:
    return f"{key[0]}_{key[1]}"


def _next_month(month: dt.date) -> dt.date:
    return dt.date(month.year + (month.month // 12), (month.month % 12) + 1, 1)


def _next_n_months(start_after: dt.date, n: int) -> list[dt.date]:
    months = []
    current = _next_month(start_after)
    for _ in range(n):
        months.append(current)
        current = _next_month(current)
    return months


def mase(actual: list[float], forecast: list[float], history: list[float], season_length: int = SEASON_LENGTH) -> float | None:
    """Mean Absolute Scaled Error (Hyndman & Koehler), scaled by the in-sample
    seasonal-naive error. None when the scale is undefined (too little history,
    or a perfectly flat one) — WAPE is the fallback score in that case."""
    if len(history) <= season_length:
        return None
    naive_errors = [abs(history[t] - history[t - season_length]) for t in range(season_length, len(history))]
    scale = statistics.fmean(naive_errors) if naive_errors else 0.0
    if scale == 0:
        return None
    mae = statistics.fmean(abs(a - f) for a, f in zip(actual, forecast, strict=True))
    return mae / scale


def wape(actual: list[float], forecast: list[float]) -> float:
    denom = sum(abs(a) for a in actual) or 1.0
    return sum(abs(a - f) for a, f in zip(actual, forecast, strict=True)) / denom


def pick_winner(candidate_scores: dict[str, dict[str, float | None]]) -> tuple[str | None, bool]:
    """Winner = lowest MASE; falls back to lowest WAPE for models with no MASE.
    Returns (winner_model_name, low_confidence)."""
    with_mase = {m: s["mase"] for m, s in candidate_scores.items() if s.get("mase") is not None}
    if with_mase:
        winner = min(with_mase, key=with_mase.get)
        return winner, with_mase[winner] > MASE_LOW_CONFIDENCE_THRESHOLD
    with_wape = {m: s["wape"] for m, s in candidate_scores.items() if s.get("wape") is not None}
    if with_wape:
        # No model has a defined MASE for this series — can't apply the MASE>1
        # confidence rule, so default to low confidence rather than silently normal.
        return min(with_wape, key=with_wape.get), True
    return None, True


@node("Agent 03", "Enough history?")
def partition_by_history(series_by_pair: dict[tuple[int, int], DemandSeries]) -> tuple[list, list]:
    enough = [s for s in series_by_pair.values() if len(s.values) >= MIN_HISTORY_MONTHS]
    insufficient = [s for s in series_by_pair.values() if len(s.values) < MIN_HISTORY_MONTHS]
    record(rows_in=len(series_by_pair), rows_out=len(enough), notes=f"{len(insufficient)} have insufficient history")
    return enough, insufficient


@node("Agent 03", "Analog item")
def forecast_by_analog(
    insufficient: list[DemandSeries], items_by_id: dict[int, Item], enough: list[DemandSeries], month_list: list[dt.date]
) -> list[ForecastResult]:
    """Borrows a similar item's (same category, same criticality) average level.
    No real seasonality signal to work with, so all 12 months get the same flat level."""
    results = []
    for series in insufficient:
        item = items_by_id[series.pair.item_id]
        analogs = [
            s for s in enough
            if items_by_id[s.pair.item_id].category == item.category
            and items_by_id[s.pair.item_id].criticality == item.criticality
            and s.values
        ]
        level = statistics.fmean([statistics.fmean(s.values) for s in analogs]) if analogs else (statistics.fmean(series.values) if series.values else 10.0)
        monthly = [MonthlyForecast(month=m, p50=level, p10=level * 0.7, p90=level * 1.3) for m in month_list]
        results.append(
            ForecastResult(
                key=(series.pair.item_id, series.pair.depot_id),
                model="analog",
                p50=level,
                p10=level * 0.7,
                p90=level * 1.3,
                backtest_error=0.4,
                confidence="low",
                monthly=monthly,
            )
        )
    record(rows_in=len(insufficient), rows_out=len(results))
    return results


@node("Agent 03", "Steady demand?")
def partition_by_pattern(enough: list[DemandSeries]) -> tuple[list, list]:
    intermittent = [s for s in enough if s.pattern == "lumpy"]
    steady_or_seasonal = [s for s in enough if s.pattern != "lumpy"]
    record(rows_in=len(enough), rows_out=len(steady_or_seasonal), notes=f"{len(intermittent)} intermittent")
    return steady_or_seasonal, intermittent


def _to_long_df(series_list: list[DemandSeries], months: list[dt.date]) -> pd.DataFrame:
    rows = []
    for s in series_list:
        values = s.values[-len(months):] if len(s.values) >= len(months) else s.values
        start = months[-len(values):]
        for d, v in zip(start, values, strict=True):
            rows.append({"unique_id": _uid((s.pair.item_id, s.pair.depot_id)), "ds": d, "y": max(v, 0.0)})
    df = pd.DataFrame(rows)
    df["ds"] = pd.to_datetime(df["ds"])
    return df


@node("Agent 03", "Intermittent model (Croston and TSB)")
def forecast_intermittent(intermittent: list[DemandSeries], months: list[dt.date]) -> dict[str, pd.DataFrame]:
    """Round 4 R6: Croston/TSB join the SeasonalNaive/AutoETS/ADIDA baseline for
    lumpy series — the winner is picked later from whichever scores best."""
    if not intermittent:
        record(rows_in=0, rows_out=0)
        return {}
    df = _to_long_df(intermittent, months)
    models = [m for _, m in BASELINE_MODELS] + [m for _, m in INTERMITTENT_ONLY_MODELS]
    sf = StatsForecast(models=models, freq="MS", n_jobs=1)
    forecast = sf.forecast(df=df, h=FORECAST_HORIZON_MONTHS)
    record(rows_in=len(df), rows_out=len(forecast))
    return {"forecast": forecast}


@node("Agent 03", "Seasonal model")
def forecast_seasonal(steady_or_seasonal: list[DemandSeries], months: list[dt.date]) -> dict[str, pd.DataFrame]:
    """Round 4 R6: SeasonalNaive/AutoETS/ADIDA all compete; the winner (by MASE,
    computed in the Backtest node) supplies p50. Prediction intervals are derived
    uniformly from each series' recent historical spread (see build_forecast_results)
    rather than per-model, since not every candidate here supports analytic
    intervals — kept simple rather than mixing interval sources by model."""
    if not steady_or_seasonal:
        record(rows_in=0, rows_out=0)
        return {}
    df = _to_long_df(steady_or_seasonal, months)
    sf = StatsForecast(models=[m for _, m in BASELINE_MODELS], freq="MS", n_jobs=1)
    forecast = sf.forecast(df=df, h=FORECAST_HORIZON_MONTHS)
    record(rows_in=len(df), rows_out=len(forecast))
    return {"forecast": forecast}


def _cross_validate_scores(
    series_list: list[DemandSeries], months: list[dt.date], model_specs: list[tuple[str, object]]
) -> dict[tuple[int, int], dict[str, dict[str, float | None]]]:
    if not series_list:
        return {}
    df = _to_long_df(series_list, months)
    history_len = min(len(s.values) for s in series_list)
    n_windows = max(1, min(BACKTEST_HOLDOUT, history_len - MIN_HISTORY_MONTHS))
    # n_jobs=1: 12 rolling windows x up to 5 models x ~230 series means AutoETS
    # gets refit thousands of times (~70s on this catalog) — tried n_jobs=-1 to
    # parallelize it, but StatsForecast's multiprocessing pool proved unreliable
    # here (observed a genuine 20+ minute deadlock with zero CPU activity and no
    # live worker processes, not just slowness) alongside this project's own
    # long-lived dev-server processes. Correctness and a gate that reliably
    # finishes beat a flaky 3x speedup — see docs/DECISIONS.md.
    sf = StatsForecast(models=[m for _, m in model_specs], freq="MS", n_jobs=1)
    try:
        cv = sf.cross_validation(df=df, h=1, n_windows=n_windows, step_size=1)
    except Exception:
        return {}

    scores: dict[tuple[int, int], dict[str, dict[str, float | None]]] = {}
    for s in series_list:
        key = (s.pair.item_id, s.pair.depot_id)
        rows = cv[cv["unique_id"] == _uid(key)].sort_values("ds")
        if rows.empty:
            continue
        actual = rows["y"].tolist()
        model_scores: dict[str, dict[str, float | None]] = {}
        for name, _ in model_specs:
            if name not in rows.columns:
                continue
            forecast_vals = rows[name].tolist()
            model_scores[name] = {"mase": mase(actual, forecast_vals, s.values), "wape": round(wape(actual, forecast_vals), 4)}
        scores[key] = model_scores
    return scores


@node("Agent 03", "Backtest")
def backtest(
    steady_or_seasonal: list[DemandSeries], intermittent: list[DemandSeries], months: list[dt.date]
) -> dict[tuple[int, int], dict[str, dict[str, float | None]]]:
    """Rolling-origin backtest (Round 4 R6): h=1, up to 12 rolling windows over
    recent history (statsforecast's cross_validation), scored per candidate model
    with MASE — WAPE as a fallback when a series' MASE scale is undefined (too
    little history, or a perfectly flat one)."""
    scores: dict[tuple[int, int], dict[str, dict[str, float | None]]] = {}
    scores.update(_cross_validate_scores(steady_or_seasonal, months, BASELINE_MODELS))
    scores.update(_cross_validate_scores(intermittent, months, BASELINE_MODELS + INTERMITTENT_ONLY_MODELS))
    record(rows_in=len(steady_or_seasonal) + len(intermittent), rows_out=len(scores))
    return scores


def _winning_monthly_p50s(row, winner: str | None, series: DemandSeries, month_list: list[dt.date]) -> list[float]:
    if winner and row is not None and not row.empty and winner in row.columns:
        sorted_row = row.sort_values("ds")
        values = sorted_row[winner].tolist()
        if len(values) >= len(month_list):
            return [max(v, 0.0) for v in values[: len(month_list)]]
    # Fallback (no winner, or the forecast call didn't return enough rows): flat
    # at the recent historical average for every month.
    level = statistics.fmean(series.values[-12:]) if series.values else 10.0
    return [level] * len(month_list)


def _build_one(
    series: DemandSeries,
    df: pd.DataFrame | None,
    candidate_scores: dict[tuple[int, int], dict[str, dict[str, float | None]]],
    month_list: list[dt.date],
) -> ForecastResult:
    """Round 4 R6/R7: p50 per month comes from whichever candidate model wins its
    series' rolling-origin backtest (lowest MASE, WAPE as a fallback); p10/p90
    are a uniform historical-spread band around each month's p50 (see
    forecast_seasonal's note on why intervals aren't taken per-model);
    confidence is "low" when MASE > 1 or undefined."""
    key = (series.pair.item_id, series.pair.depot_id)
    row = df[df["unique_id"] == _uid(key)] if df is not None else None
    scores = candidate_scores.get(key, {})
    winner, low_confidence = pick_winner(scores)
    monthly_p50s = _winning_monthly_p50s(row, winner, series, month_list)
    spread = statistics.pstdev(series.values[-12:]) if len(series.values) >= 2 else statistics.fmean(monthly_p50s) * 0.15
    monthly = [
        MonthlyForecast(month=m, p50=p50, p10=max(p50 - Z80 * spread, 0.0), p90=max(p50 + Z80 * spread, p50))
        for m, p50 in zip(month_list, monthly_p50s, strict=True)
    ]
    winner_score = scores.get(winner, {}) if winner else {}
    backtest_error = winner_score.get("mase") if winner_score.get("mase") is not None else winner_score.get("wape", 0.3)
    return ForecastResult(
        key=key, model=winner or "analog", p50=monthly[0].p50, p10=monthly[0].p10, p90=monthly[0].p90,
        backtest_error=round(backtest_error, 4), confidence="low" if low_confidence else "normal",
        candidate_scores=scores, monthly=monthly,
    )


@node("Agent 03", "Forecast with range")
def build_forecast_results(
    steady_or_seasonal: list[DemandSeries],
    intermittent: list[DemandSeries],
    seasonal_out: dict[str, pd.DataFrame],
    intermittent_out: dict[str, pd.DataFrame],
    candidate_scores: dict[tuple[int, int], dict[str, dict[str, float | None]]],
    month_list: list[dt.date],
) -> list[ForecastResult]:
    seasonal_df = seasonal_out.get("forecast")
    intermittent_df = intermittent_out.get("forecast")
    results = [_build_one(s, seasonal_df, candidate_scores, month_list) for s in steady_or_seasonal]
    results += [_build_one(s, intermittent_df, candidate_scores, month_list) for s in intermittent]
    record(rows_out=len(results))
    return results


@node("Agent 03", "Forecast store")
def store_forecasts(session: Session, all_results: list[ForecastResult]) -> list[Forecast]:
    """Round 4 R7: one row per item-depot per forecasted month (12), not just
    the next one — GET /items/{pl}/depots/{depot}/forecast reads these back."""
    stored = []
    for r in all_results:
        for m in r.monthly:
            existing = session.query(Forecast).filter_by(item_id=r.key[0], depot_id=r.key[1], month=m.month).one_or_none()
            version = (existing.version + 1) if existing else 1
            if existing:
                session.delete(existing)
                session.flush()
            row = Forecast(
                item_id=r.key[0], depot_id=r.key[1], model=r.model, version=version, month=m.month,
                p50=m.p50, p10=m.p10, p90=m.p90, backtest_error=r.backtest_error, confidence=r.confidence,
                candidate_scores=r.candidate_scores,
            )
            session.add(row)
            stored.append(row)
    session.commit()
    record(rows_in=len(all_results), rows_out=len(stored))
    return stored


def run(
    session: Session,
    series_by_pair: dict[tuple[int, int], DemandSeries],
    items_by_id: dict[int, Item],
    months: list[dt.date],
) -> dict[tuple[int, int], ForecastResult]:
    month_list = _next_n_months(months[-1], FORECAST_HORIZON_MONTHS)
    enough, insufficient = partition_by_history(series_by_pair)
    analog_results = forecast_by_analog(insufficient, items_by_id, enough, month_list)

    steady_or_seasonal, intermittent = partition_by_pattern(enough)
    seasonal_out = forecast_seasonal(steady_or_seasonal, months)
    intermittent_out = forecast_intermittent(intermittent, months)
    candidate_scores = backtest(steady_or_seasonal, intermittent, months)
    model_results = build_forecast_results(steady_or_seasonal, intermittent, seasonal_out, intermittent_out, candidate_scores, month_list)

    all_results = analog_results + model_results
    store_forecasts(session, all_results)
    return {r.key: r for r in all_results}
