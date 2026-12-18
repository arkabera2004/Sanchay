"""Steady forecaster (Board 4 S4.02): simple exponential smoothing (SES)
vs. a damped-trend ETS, chosen per pair by AICc - the damped trend only
wins when it earns back its extra parameter's complexity cost.
"""

from __future__ import annotations

import datetime as dt

import pandas as pd
from statsmodels.tsa.exponential_smoothing.ets import ETSModel

from wayam_sanchay.models import ForecastResult, next_months

PREDICTION_INTERVAL_ALPHA = 0.20  # alpha=0.20 -> an 80% interval -> q10/q90


def _fit(series: pd.Series, trend: str | None, damped_trend: bool):
    return ETSModel(series, error="add", trend=trend, damped_trend=damped_trend, seasonal=None).fit(disp=False)


def forecast_steady(series: list[float], months: list[dt.date], horizon: int = 12) -> ForecastResult:
    index = pd.date_range("2000-01-01", periods=len(series), freq="MS")
    pd_series = pd.Series([max(0.0, v) for v in series], index=index)

    candidates = {
        "SES": _fit(pd_series, trend=None, damped_trend=False),
        "damped-trend ETS": _fit(pd_series, trend="add", damped_trend=True),
    }
    best_name = min(candidates, key=lambda name: candidates[name].aicc)
    best = candidates[best_name]

    prediction = best.get_prediction(start=len(series), end=len(series) + horizon - 1)
    summary = prediction.summary_frame(alpha=PREDICTION_INTERVAL_ALPHA)

    return ForecastResult(
        model=best_name,
        horizon_months=next_months(months, horizon),
        q10=[max(0.0, v) for v in summary["pi_lower"].tolist()],
        q50=[max(0.0, v) for v in summary["mean"].tolist()],
        q90=[max(0.0, v) for v in summary["pi_upper"].tolist()],
        drivers={"aicc_ses": candidates["SES"].aicc, "aicc_damped": candidates["damped-trend ETS"].aicc},
    )
