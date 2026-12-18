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

import pandas as pd

from wayam_sanchay.forecasters.seasonal_categories import CATEGORY_FEATURE_NAMES, category_row
from wayam_sanchay.forecasters.seasonal_exog import EXOG_FEATURE_NAMES, exog_row
from wayam_sanchay.forecasters.seasonal_features import FEATURE_NAMES, build_features

TRAIN_END = 24
VAL_END = 30

ALL_FEATURE_NAMES = FEATURE_NAMES + EXOG_FEATURE_NAMES + CATEGORY_FEATURE_NAMES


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
