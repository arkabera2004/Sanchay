"""SARIMA challenger for the global Seasonal model (Board 4 S4R.12):
same exogenous inputs (fleet/overhaul), same backtest window as the
training frame's own "backtest" split (months 30-35) - whichever of
the two scores lower WAPE on that window wins, per pair.
"""

from __future__ import annotations

from statsmodels.tsa.statespace.sarimax import SARIMAX

from wayam_sanchay.backtest import wape
from wayam_sanchay.confidence import conformal_margin, widen_to_margin
from wayam_sanchay.forecasters.seasonal_exog import exog_row
from wayam_sanchay.forecasters.seasonal_global import SeasonalPairInput, forecast_pair, grouped_shap_drivers, predict_quantiles
from wayam_sanchay.models import ForecastResult, next_months
from wayam_sanchay.rules import _fallback_forecast, apply_output_rules

SARIMA_ORDER = (1, 1, 1)
SARIMA_SEASONAL_ORDER = (1, 0, 0, 12)


def sarima_backtest_forecast(pair: SeasonalPairInput, fleet: dict, overhaul: dict, backtest_start: int) -> list[float]:
    """Fits SARIMAX on the pair's own months before `backtest_start`,
    forecasting the remaining known months with the same fleet/overhaul
    exog the global model uses. Returns an all-zero forecast (a
    guaranteed loss against any real model) if the fit fails, rather
    than raising - a challenger that can't fit just loses."""
    n_ahead = len(pair.series) - backtest_start
    exog = [exog_row(pair.depot, m, fleet, overhaul) for m in pair.months]
    return _fit_and_forecast(pair.series[:backtest_start], exog[:backtest_start], exog[backtest_start : backtest_start + n_ahead])


def sarima_horizon_forecast(pair: SeasonalPairInput, fleet: dict, overhaul: dict, horizon: int) -> list[float]:
    """Fits SARIMAX on the pair's full known history, forecasting
    `horizon` months beyond it with planned future fleet/overhaul
    exog."""
    future_months = next_months(pair.months, horizon)
    train_exog = [exog_row(pair.depot, m, fleet, overhaul) for m in pair.months]
    future_exog = [exog_row(pair.depot, m, fleet, overhaul) for m in future_months]
    return _fit_and_forecast(pair.series, train_exog, future_exog)


def _fit_and_forecast(train_series: list[float], train_exog: list[list[float]], future_exog: list[list[float]]) -> list[float]:
    n_ahead = len(future_exog)
    try:
        model = SARIMAX(
            train_series, exog=train_exog, order=SARIMA_ORDER, seasonal_order=SARIMA_SEASONAL_ORDER,
            enforce_stationarity=False, enforce_invertibility=False,
        )
        fit = model.fit(disp=False)
        forecast = fit.forecast(steps=n_ahead, exog=future_exog)
        return [max(0.0, float(v)) for v in forecast]
    except Exception:  # noqa: BLE001 - a challenger that fails to fit just loses
        return [0.0] * n_ahead


def choose_winner(
    pair: SeasonalPairInput, frame, models: dict, fleet: dict, overhaul: dict, backtest_start: int = 30,
) -> dict:
    """Backtests the global LightGBM model and the SARIMA challenger on
    the same pair's held-out backtest window, and returns which one
    wins plus both scores."""
    pair_rows = frame[(frame["key"] == f"{pair.pl_number}|{pair.depot}") & (frame["month_index"] >= backtest_start)]
    actual = pair_rows["target"].tolist()
    scale = pair_rows["scale"].iloc[0] if len(pair_rows) else 1.0
    actual_real = [a * scale for a in actual]

    lgbm_pred = [v * scale for v in predict_quantiles(models, pair_rows)["q50"]]
    lgbm_wape = wape(actual_real, lgbm_pred)

    sarima_pred = sarima_backtest_forecast(pair, fleet, overhaul, backtest_start)
    sarima_wape = wape(actual_real, sarima_pred)

    winner = "sarima" if sarima_wape < lgbm_wape else "lightgbm_quantile"
    winner_pred = sarima_pred if winner == "sarima" else lgbm_pred
    return {
        "winner": winner, "lightgbm_wape": lgbm_wape, "sarima_wape": sarima_wape,
        "backtest_rows": [{"actual": a, "forecast": f} for a, f in zip(actual_real, winner_pred, strict=True)],
    }


def forecast_with_challenger(
    pair: SeasonalPairInput, models: dict, frame, fleet: dict, overhaul: dict, items: dict, horizon: int,
) -> tuple[dict[str, list[float]], dict]:
    """The pair's horizon forecast from whichever model won its own
    backtest, plus the winner/score metadata (S4R.20's "winner vs
    challenger scores")."""
    scores = choose_winner(pair, frame, models, fleet, overhaul)
    if scores["winner"] == "lightgbm_quantile":
        out = forecast_pair(models, pair, horizon, fleet, overhaul, items)
    else:
        point = sarima_horizon_forecast(pair, fleet, overhaul, horizon)
        # SARIMAX gives no native quantiles; start from a flat +/-20%
        # band, then widen it to the pair's own backtest below (Board
        # 4: 80% coverage on the backtest, not a fixed multiplier).
        out = {"q10": [v * 0.8 for v in point], "q50": point, "q90": [v * 1.2 for v in point]}

    margin = conformal_margin(scores["backtest_rows"])
    out["q10"], out["q90"] = widen_to_margin(out["q10"], out["q90"], margin)

    pair_rows = frame[frame["key"] == f"{pair.pl_number}|{pair.depot}"]
    out["drivers"] = grouped_shap_drivers(models["q50"], pair_rows)
    return out, scores


def safe_forecast_with_challenger(
    pair: SeasonalPairInput, models: dict, frame, fleet: dict, overhaul: dict, items: dict, horizon: int = 12,
) -> tuple[ForecastResult, dict | None]:
    """forecast_with_challenger(), rule-applied, falling back to the
    naive trailing-average model (same as every other pattern's
    safe_forecast) if the global model or its challenger raise for this
    pair - one bad pair never fails the whole run."""
    try:
        out, scores = forecast_with_challenger(pair, models, frame, fleet, overhaul, items, horizon)
        result = ForecastResult(
            model=f"global LightGBM ({scores['winner']})", horizon_months=next_months(pair.months, horizon),
            q10=out["q10"], q50=out["q50"], q90=out["q90"], drivers=out["drivers"],
        )
    except Exception:  # noqa: BLE001 - any model failure degrades to the fallback, never propagates
        result = _fallback_forecast(pair.series, pair.months, horizon)
        scores = None
    return apply_output_rules(result), scores
