"""The one global Seasonal model's training frame (Board 4 S4R.08): a
row per (pair, month) across every Seasonal pair, target = that
month's issues divided by the pair's own first-12-months mean (so one
model can learn a shared seasonal *shape* instead of each pair's raw
level), split by calendar time - never randomly - into train (months
0-23), validate (24-29), and backtest (30-35) of a 36-month history.
"""

from __future__ import annotations

import datetime as dt
from dataclasses import dataclass

import lightgbm as lgb
import pandas as pd

from wayam_sanchay.forecasters.seasonal_categories import CATEGORY_FEATURE_NAMES, category_row
from wayam_sanchay.forecasters.seasonal_exog import EXOG_FEATURE_NAMES, exog_row
from wayam_sanchay.forecasters.seasonal_features import FEATURE_NAMES, build_features

TRAIN_END = 24
VAL_END = 30

ALL_FEATURE_NAMES = FEATURE_NAMES + EXOG_FEATURE_NAMES + CATEGORY_FEATURE_NAMES

LGBM_PARAMS = {
    "n_estimators": 400, "learning_rate": 0.05, "num_leaves": 31, "min_child_samples": 20,
    "feature_fraction": 0.8, "verbosity": -1, "random_state": 73,
}
QUANTILES = {"q10": 0.1, "q50": 0.5, "q90": 0.9}
EARLY_STOPPING_ROUNDS = 30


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
