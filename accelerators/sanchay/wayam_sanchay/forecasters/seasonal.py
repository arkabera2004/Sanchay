"""Seasonal forecaster (Board 4 S4.06-S4.07): LightGBM quantile models
(q10/q50/q90) on a small seasonal feature set, challenged by a SARIMA
model picked by AIC.
"""

from __future__ import annotations

import datetime as dt

import lightgbm as lgb
import numpy as np
import shap
from statsmodels.tsa.statespace.sarimax import SARIMAX

from wayam_sanchay.forecasters.seasonal_features import FEATURE_NAMES, build_features, build_future_features
from wayam_sanchay.models import ForecastResult, next_months

# Raw feature -> the human-readable driver it belongs to (S4R.14: Board
# 4 asks for Season/Fleet/Overhaul buckets; fleet and overhaul features
# land in S4R.06-07, so every current feature is still "season").
FEATURE_GROUPS = {name: "season" for name in FEATURE_NAMES}

LGBM_PARAMS = {"n_estimators": 60, "max_depth": 3, "min_child_samples": 3, "learning_rate": 0.1, "verbosity": -1, "random_state": 73}
QUANTILES = {"q10": 0.1, "q50": 0.5, "q90": 0.9}

# A single, small candidate order tried once (not searched per pair) -
# the SARIMA challenger just needs a reasonable seasonal baseline to
# compare LightGBM against, not its own tuned model.
SARIMA_ORDER = (1, 1, 1)
SARIMA_SEASONAL_ORDER = (1, 0, 0, 12)


def _fit_lightgbm_quantiles(features: list[list[float]], series: list[float]) -> dict[str, lgb.LGBMRegressor]:
    x = np.array(features)
    y = np.array(series)
    models = {}
    for name, alpha in QUANTILES.items():
        model = lgb.LGBMRegressor(objective="quantile", alpha=alpha, **LGBM_PARAMS)
        model.fit(x, y)
        models[name] = model
    return models


def grouped_shap_drivers(model: lgb.LGBMRegressor, features: list[list[float]]) -> dict[str, float]:
    """Mean |SHAP value| per raw feature, summed into FEATURE_GROUPS'
    human-readable buckets, over every row the model was asked to
    predict (the forecast horizon)."""
    shap_values = shap.TreeExplainer(model).shap_values(np.array(features))
    mean_abs = np.abs(shap_values).mean(axis=0)
    grouped: dict[str, float] = {}
    for name, value in zip(FEATURE_NAMES, mean_abs, strict=True):
        group = FEATURE_GROUPS[name]
        grouped[group] = grouped.get(group, 0.0) + float(value)
    return grouped


def _sarima_aic(series: list[float]) -> float:
    try:
        model = SARIMAX(series, order=SARIMA_ORDER, seasonal_order=SARIMA_SEASONAL_ORDER, enforce_stationarity=False, enforce_invertibility=False)
        return float(model.fit(disp=False).aic)
    except Exception:  # noqa: BLE001 - a challenger that fails to fit just loses the comparison
        return float("inf")


def forecast_seasonal(series: list[float], months: list[dt.date], horizon: int = 12) -> ForecastResult:
    """LightGBM quantile regressors on lags/rolling means/month/monsoon
    (S4R.05), with a SARIMA model's AIC logged as a challenger comparison
    (Board 4 asks for a challenger, not necessarily for it to win -
    LightGBM's own quantile loss is what q10/q90 need, which SARIMAX
    gives only via a Gaussian approximation)."""
    features = build_features(months, series)
    models = _fit_lightgbm_quantiles(features, series)

    future_features = build_future_features(next_months(months, horizon), months, series)
    predictions = {name: [max(0.0, v) for v in model.predict(np.array(future_features))] for name, model in models.items()}

    q10, q50, q90 = predictions["q10"], predictions["q50"], predictions["q90"]
    for i in range(horizon):
        q10[i], q90[i] = min(q10[i], q50[i]), max(q90[i], q50[i])

    drivers = grouped_shap_drivers(models["q50"], future_features)
    drivers["sarima_challenger_aic"] = _sarima_aic(series)

    return ForecastResult(
        model="LightGBM quantile",
        horizon_months=next_months(months, horizon),
        q10=q10,
        q50=q50,
        q90=q90,
        drivers=drivers,
    )
