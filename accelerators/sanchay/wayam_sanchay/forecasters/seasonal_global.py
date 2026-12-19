"""The one global Seasonal model's training frame (Board 4 S4R.08): a
row per (pair, month) across every Seasonal pair, target = that
month's issues divided by the pair's own first-12-months mean (so one
model can learn a shared seasonal *shape* instead of each pair's raw
level), split by calendar time - never randomly - into train (months
0-23), validate (24-29), and backtest (30-35) of a 36-month history.
"""

from __future__ import annotations

import datetime as dt
import json
from dataclasses import dataclass
from pathlib import Path

import lightgbm as lgb
import numpy as np
import pandas as pd
import shap

from wayam_sanchay.forecasters.seasonal_categories import CATEGORY_FEATURE_NAMES, category_row
from wayam_sanchay.forecasters.seasonal_exog import EXOG_FEATURE_NAMES, exog_row
from wayam_sanchay.forecasters.seasonal_features import FEATURE_NAMES, build_features, build_future_features
from wayam_sanchay.models import next_months
from wayam_sanchay.store import DB_PATH

MODELS_DIR = DB_PATH.parent / "sanchay" / "models"

TRAIN_END = 24
VAL_END = 30

ALL_FEATURE_NAMES = FEATURE_NAMES + EXOG_FEATURE_NAMES + CATEGORY_FEATURE_NAMES

LGBM_PARAMS = {
    "n_estimators": 400, "learning_rate": 0.05, "num_leaves": 31, "min_child_samples": 20,
    "feature_fraction": 0.8, "verbosity": -1, "random_state": 73,
}
QUANTILES = {"q10": 0.1, "q50": 0.5, "q90": 0.9}
EARLY_STOPPING_ROUNDS = 30

# Every raw feature -> the human-readable driver it belongs to (S4R.14:
# Board 4 asks for Season/Fleet/Overhaul, summing to 100%).
FEATURE_GROUPS = {name: "season" for name in FEATURE_NAMES + CATEGORY_FEATURE_NAMES}
FEATURE_GROUPS["wagons_based"] = "fleet"
FEATURE_GROUPS["overhaul_due_0"] = FEATURE_GROUPS["overhaul_due_1"] = FEATURE_GROUPS["overhaul_due_2"] = "overhaul"


@dataclass
class SeasonalPairInput:
    pl_number: str
    depot: str
    months: list[dt.date]
    series: list[float]


def pair_scale(series: list[float]) -> float:
    """The pair's own first-12-months mean, floored at 1.0 so a
    near-zero-demand pair doesn't blow up the ratio target."""
    first_year = series[:12]
    mean = sum(first_year) / len(first_year) if first_year else 0.0
    return max(mean, 1.0)


def build_training_frame(
    pairs: list[SeasonalPairInput], fleet: dict, overhaul: dict, items: dict,
) -> pd.DataFrame:
    """One row per (pair, month), with a `split` column of "train"/
    "val"/"backtest" by month index, and `key` to trace a row back to
    its pair for recursive forecasting later."""
    rows = []
    for pair in pairs:
        scale = pair_scale(pair.series)
        feature_rows = build_features(pair.months, pair.series)
        for i, month in enumerate(pair.months):
            split = "train" if i < TRAIN_END else "val" if i < VAL_END else "backtest"
            row = {
                "key": f"{pair.pl_number}|{pair.depot}",
                "month_index": i,
                "split": split,
                "target": pair.series[i] / scale,
                "scale": scale,
            }
            row.update(zip(FEATURE_NAMES, feature_rows[i], strict=True))
            row.update(zip(EXOG_FEATURE_NAMES, exog_row(pair.depot, month, fleet, overhaul), strict=True))
            row.update(zip(CATEGORY_FEATURE_NAMES, category_row(pair.pl_number, pair.depot, items), strict=True))
            rows.append(row)
    frame = pd.DataFrame(rows)
    for col in CATEGORY_FEATURE_NAMES:
        frame[col] = frame[col].astype("category")
    return frame


def train_global_models(frame: pd.DataFrame) -> dict[str, lgb.LGBMRegressor]:
    """Three LightGBM quantile regressors (q10/q50/q90), trained on
    `frame`'s "train" split and early-stopped on its "val" split - the
    one model shared across every Seasonal pair (Board 4's "The one
    trained model")."""
    train = frame[frame["split"] == "train"]
    val = frame[frame["split"] == "val"]
    x_train, y_train = train[ALL_FEATURE_NAMES], train["target"]
    x_val, y_val = val[ALL_FEATURE_NAMES], val["target"]

    models = {}
    for name, alpha in QUANTILES.items():
        model = lgb.LGBMRegressor(objective="quantile", alpha=alpha, **LGBM_PARAMS)
        model.fit(
            x_train, y_train, eval_X=x_val, eval_y=y_val,
            callbacks=[lgb.early_stopping(EARLY_STOPPING_ROUNDS, verbose=False)],
        )
        models[name] = model
    return models


def save_models(models: dict[str, lgb.LGBMRegressor], frame: pd.DataFrame, out_dir: Path = MODELS_DIR) -> None:
    """One LightGBM text model per quantile plus a sidecar json of the
    feature list and training-months/scores, so every weekly run can
    retrain from scratch and a later run can still inspect what the
    last one used (Board 4: "retrained inside every weekly run")."""
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, model in models.items():
        model.booster_.save_model(str(out_dir / f"seasonal_{name}.txt"))
    meta = {
        "features": ALL_FEATURE_NAMES,
        "n_train_rows": int((frame["split"] == "train").sum()),
        "n_val_rows": int((frame["split"] == "val").sum()),
        "n_pairs": frame["key"].nunique(),
        "best_iteration": {name: model.booster_.best_iteration for name, model in models.items()},
    }
    (out_dir / "seasonal_meta.json").write_text(json.dumps(meta, indent=2))


def load_models(models_dir: Path = MODELS_DIR) -> dict[str, lgb.Booster] | None:
    """Loads the three saved boosters, or None if no run has trained
    one yet (a cold start falls back to per-pair fitting - see
    forecasters/seasonal.py)."""
    paths = {name: models_dir / f"seasonal_{name}.txt" for name in QUANTILES}
    if not all(p.exists() for p in paths.values()):
        return None
    return {name: lgb.Booster(model_file=str(path)) for name, path in paths.items()}


def _feature_row_frame(feature_values: list[float], names: list[str]) -> pd.DataFrame:
    row = pd.DataFrame([dict(zip(names, feature_values, strict=True))])
    for col in CATEGORY_FEATURE_NAMES:
        row[col] = row[col].astype("category")
    return row


def forecast_pair(
    models: dict, pair: SeasonalPairInput, horizon: int, fleet: dict, overhaul: dict, items: dict,
) -> dict[str, list[float]]:
    """A single pair's horizon forecast from the global model (S4R.11):
    recursive for the lag/rolling features (each month's own q50
    prediction feeds the next month's lags, same as a real forecast run
    would only ever have its own prior forecasts to look back on),
    planned fleet/overhaul for the future months, multiplied back by
    the pair's own scale."""
    scale = pair_scale(pair.series)
    extended_months, extended_series = list(pair.months), list(pair.series)
    out = {"q10": [], "q50": [], "q90": []}
    for _ in range(horizon):
        next_month = next_months(extended_months, 1)[0]
        seasonal_feats = build_future_features([next_month], extended_months, extended_series)[0]
        exog_feats = exog_row(pair.depot, next_month, fleet, overhaul)
        cat_feats = category_row(pair.pl_number, pair.depot, items)
        row = _feature_row_frame([*seasonal_feats, *exog_feats, *cat_feats], ALL_FEATURE_NAMES)

        preds = predict_quantiles(models, row)
        out["q10"].append(max(0.0, preds["q10"][0] * scale))
        out["q50"].append(max(0.0, preds["q50"][0] * scale))
        out["q90"].append(max(0.0, preds["q90"][0] * scale))

        extended_months.append(next_month)
        extended_series.append(preds["q50"][0] * scale)
    return out


def grouped_shap_drivers(model, features: pd.DataFrame) -> dict[str, float]:
    """Mean |SHAP value| per raw feature on q50, summed into Season/
    Fleet/Overhaul and normalized to percentages that sum to 100
    (Board 4 S4R.14) - 0.0 for every group if the model has no signal
    at all on this feature row (e.g. a constant series)."""
    shap_values = shap.TreeExplainer(model).shap_values(features[ALL_FEATURE_NAMES])
    mean_abs = np.abs(shap_values).mean(axis=0)
    raw: dict[str, float] = {}
    for name, value in zip(ALL_FEATURE_NAMES, mean_abs, strict=True):
        group = FEATURE_GROUPS[name]
        raw[group] = raw.get(group, 0.0) + float(value)
    total = sum(raw.values())
    if total == 0:
        return dict.fromkeys(raw, 0.0)
    return {group: 100.0 * value / total for group, value in raw.items()}


def predict_quantiles(models: dict[str, lgb.LGBMRegressor], features: pd.DataFrame) -> dict[str, list[float]]:
    """Predicts q10/q50/q90 and sorts each row so low <= mid <= high -
    independently-fit quantile models aren't guaranteed to agree on
    ordering."""
    raw = {name: model.predict(features[ALL_FEATURE_NAMES]) for name, model in models.items()}
    q10, q50, q90 = raw["q10"], raw["q50"], raw["q90"]
    sorted_rows = [sorted((a, b, c)) for a, b, c in zip(q10, q50, q90, strict=True)]
    return {
        "q10": [row[0] for row in sorted_rows],
        "q50": [row[1] for row in sorted_rows],
        "q90": [row[2] for row in sorted_rows],
    }
