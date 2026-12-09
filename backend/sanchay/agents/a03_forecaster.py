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
from statsforecast.models import TSB, AutoETS, CrostonClassic

from sanchay.agents.a02_profiler import DemandSeries
from sanchay.models import Forecast, Item
from sanchay.node import node, record

MIN_HISTORY_MONTHS = 12
BACKTEST_HOLDOUT = 12
Z80 = 1.2816


@dataclass
class ForecastResult:
    key: tuple[int, int]
    model: str
    p50: float
    p10: float
    p90: float
    backtest_error: float
    confidence: str


def _uid(key: tuple[int, int]) -> str:
    return f"{key[0]}_{key[1]}"


def _next_month(month: dt.date) -> dt.date:
    return dt.date(month.year + (month.month // 12), (month.month % 12) + 1, 1)


@node("Agent 03", "Enough history?")
def partition_by_history(series_by_pair: dict[tuple[int, int], DemandSeries]) -> tuple[list, list]:
    enough = [s for s in series_by_pair.values() if len(s.values) >= MIN_HISTORY_MONTHS]
    insufficient = [s for s in series_by_pair.values() if len(s.values) < MIN_HISTORY_MONTHS]
    record(rows_in=len(series_by_pair), rows_out=len(enough), notes=f"{len(insufficient)} have insufficient history")
    return enough, insufficient


@node("Agent 03", "Analog item")
def forecast_by_analog(insufficient: list[DemandSeries], items_by_id: dict[int, Item], enough: list[DemandSeries]) -> list[ForecastResult]:
    """Borrows a similar item's (same category, same criticality) average level."""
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
        results.append(
            ForecastResult(
                key=(series.pair.item_id, series.pair.depot_id),
                model="analog",
                p50=level,
                p10=level * 0.7,
                p90=level * 1.3,
                backtest_error=0.4,
                confidence="low",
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
    if not intermittent:
        record(rows_in=0, rows_out=0)
        return {}
    df = _to_long_df(intermittent, months)
    sf = StatsForecast(models=[CrostonClassic(), TSB(alpha_d=0.2, alpha_p=0.2)], freq="MS", n_jobs=1)
    forecast = sf.forecast(df=df, h=1)
    record(rows_in=len(df), rows_out=len(forecast))
    return {"forecast": forecast}


@node("Agent 03", "Seasonal model")
def forecast_seasonal(steady_or_seasonal: list[DemandSeries], months: list[dt.date]) -> dict[str, pd.DataFrame]:
    if not steady_or_seasonal:
        record(rows_in=0, rows_out=0)
        return {}
    df = _to_long_df(steady_or_seasonal, months)
    sf = StatsForecast(models=[AutoETS(season_length=12)], freq="MS", n_jobs=1)
    forecast = sf.forecast(df=df, h=1, level=[80])
    record(rows_in=len(df), rows_out=len(forecast))
    return {"forecast": forecast}


@node("Agent 03", "Backtest")
def backtest(series_list: list[DemandSeries], months: list[dt.date], holdout: int = BACKTEST_HOLDOUT) -> dict[tuple[int, int], float]:
    """WAPE on the last `holdout` months, using a seasonal-naive baseline as the quick check."""
    errors: dict[tuple[int, int], float] = {}
    for s in series_list:
        key = (s.pair.item_id, s.pair.depot_id)
        if len(s.values) <= holdout + 12:
            errors[key] = 0.35
            continue
        actual = s.values[-holdout:]
        naive = s.values[-holdout - 12 : -12]
        denom = sum(abs(a) for a in actual) or 1.0
        wape = sum(abs(a - n) for a, n in zip(actual, naive, strict=True)) / denom
        errors[key] = round(wape, 3)
    record(rows_in=len(series_list), rows_out=len(errors))
    return errors


@node("Agent 03", "Forecast with range")
def build_forecast_results(
    steady_or_seasonal: list[DemandSeries],
    intermittent: list[DemandSeries],
    seasonal_out: dict[str, pd.DataFrame],
    intermittent_out: dict[str, pd.DataFrame],
    errors: dict[tuple[int, int], float],
) -> list[ForecastResult]:
    results = []

    seasonal_df = seasonal_out.get("forecast")
    for s in steady_or_seasonal:
        key = (s.pair.item_id, s.pair.depot_id)
        row = seasonal_df[seasonal_df["unique_id"] == _uid(key)] if seasonal_df is not None else None
        if row is not None and not row.empty:
            p50 = float(row["AutoETS"].iloc[0])
            lo = float(row.get("AutoETS-lo-80", row["AutoETS"]).iloc[0])
            hi = float(row.get("AutoETS-hi-80", row["AutoETS"]).iloc[0])
        else:
            p50 = statistics.fmean(s.values[-12:]) if s.values else 10.0
            spread = statistics.pstdev(s.values[-12:]) if len(s.values) >= 2 else p50 * 0.15
            lo, hi = p50 - Z80 * spread, p50 + Z80 * spread
        err = errors.get(key, 0.2)
        results.append(
            ForecastResult(
                key=key, model="AutoETS", p50=max(p50, 0), p10=max(lo, 0), p90=max(hi, p50),
                backtest_error=err, confidence="low" if err > 0.3 else "normal",
            )
        )

    intermittent_df = intermittent_out.get("forecast")
    for s in intermittent:
        key = (s.pair.item_id, s.pair.depot_id)
        row = intermittent_df[intermittent_df["unique_id"] == _uid(key)] if intermittent_df is not None else None
        if row is not None and not row.empty:
            candidates = [c for c in ("TSB", "CrostonClassic") if c in row.columns]
            p50 = float(row[candidates[0]].iloc[0]) if candidates else (statistics.fmean(s.values) if s.values else 1.0)
        else:
            p50 = statistics.fmean(s.values) if s.values else 1.0
        err = errors.get(key, 0.4)
        results.append(
            ForecastResult(
                key=key, model="CrostonTSB", p50=max(p50, 0), p10=max(p50 * 0.4, 0), p90=p50 * 1.8,
                backtest_error=err, confidence="low" if err > 0.3 else "normal",
            )
        )

    record(rows_out=len(results))
    return results


@node("Agent 03", "Forecast store")
def store_forecasts(session: Session, all_results: list[ForecastResult], month: dt.date) -> list[Forecast]:
    stored = []
    for r in all_results:
        existing = session.query(Forecast).filter_by(item_id=r.key[0], depot_id=r.key[1], month=month).one_or_none()
        version = (existing.version + 1) if existing else 1
        if existing:
            session.delete(existing)
            session.flush()
        row = Forecast(
            item_id=r.key[0], depot_id=r.key[1], model=r.model, version=version, month=month,
            p50=r.p50, p10=r.p10, p90=r.p90, backtest_error=r.backtest_error, confidence=r.confidence,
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
    enough, insufficient = partition_by_history(series_by_pair)
    analog_results = forecast_by_analog(insufficient, items_by_id, enough)

    steady_or_seasonal, intermittent = partition_by_pattern(enough)
    seasonal_out = forecast_seasonal(steady_or_seasonal, months)
    intermittent_out = forecast_intermittent(intermittent, months)
    errors = backtest(steady_or_seasonal + intermittent, months)
    model_results = build_forecast_results(steady_or_seasonal, intermittent, seasonal_out, intermittent_out, errors)

    all_results = analog_results + model_results
    store_forecasts(session, all_results, month=_next_month(months[-1]))
    return {r.key: r for r in all_results}
