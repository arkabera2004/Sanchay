"""Steady forecaster (Board 4 S4.02): simple exponential smoothing (SES)
vs. a damped-trend ETS, chosen per pair by AICc - the damped trend only
wins when it earns back its extra parameter's complexity cost.
"""

from __future__ import annotations

import datetime as dt

import pandas as pd
from statsmodels.tsa.exponential_smoothing.ets import ETSModel

from wayam_sanchay.confidence import backtest_residuals, split_conformal_range
from wayam_sanchay.models import ForecastResult, next_months


def _series_index(series: list[float]) -> pd.Series:
    index = pd.date_range("2000-01-01", periods=len(series), freq="MS")
    return pd.Series([max(0.0, v) for v in series], index=index)


def _fit(series: pd.Series, trend: str | None, damped_trend: bool):
    return ETSModel(series, error="add", trend=trend, damped_trend=damped_trend, seasonal=None).fit(disp=False)


def _one_step_point(series: list[float], trend: str | None, damped_trend: bool) -> float:
    """A single step-ahead point forecast from refitting the same model
    family on `series` - the point_forecast callable backtest_residuals
    needs to score this model's own one-month-ahead errors."""
    fit = _fit(_series_index(series), trend, damped_trend)
    prediction = fit.get_prediction(start=len(series), end=len(series))
    return max(0.0, float(prediction.summary_frame()["mean"].iloc[0]))


def forecast_steady(series: list[float], months: list[dt.date], horizon: int = 12) -> ForecastResult:
    pd_series = _series_index(series)

    candidates = {
        "SES": _fit(pd_series, trend=None, damped_trend=False),
        "damped-trend ETS": _fit(pd_series, trend="add", damped_trend=True),
    }
    best_name = min(candidates, key=lambda name: candidates[name].aicc)
    best = candidates[best_name]
    trend, damped_trend = (None, False) if best_name == "SES" else ("add", True)

    prediction = best.get_prediction(start=len(series), end=len(series) + horizon - 1)
    point_forecasts = [max(0.0, v) for v in prediction.summary_frame()["mean"].tolist()]

    residuals = backtest_residuals(series, lambda train: _one_step_point(train, trend, damped_trend))
    q10, q90 = [], []
    for k, point in enumerate(point_forecasts, start=1):
        lo, hi = split_conformal_range(residuals, point, months_ahead=k)
        q10.append(lo)
        q90.append(hi)

    return ForecastResult(
        model=best_name,
        horizon_months=next_months(months, horizon),
        q10=q10,
        q50=point_forecasts,
        q90=q90,
        drivers={"aicc_ses": candidates["SES"].aicc, "aicc_damped": candidates["damped-trend ETS"].aicc},
    )
