"""fleet_holdings.csv + overhaul_schedule.csv — 576 rows each (48 months x 12
depots: 36 history + 12 planned-ahead, Board 5 S2.09)."""

from __future__ import annotations

import datetime as dt
import random

from genlib.months import all_months


def build_fleet_holdings(rng: random.Random, depots, as_of: dt.date) -> list[dict]:
    rows = []
    for depot in depots:
        base = depot.wagons_based
        level = base
        for month in all_months(as_of):
            level = max(level + rng.randint(-15, 20), base // 2)
            rows.append({"depot_code": depot.code, "month": month.isoformat(), "wagons_based": level})
    return rows


def build_overhaul_schedule(rng: random.Random, depots, as_of: dt.date) -> list[dict]:
    rows = []
    for depot in depots:
        base_rate = depot.wagons_based * 0.02  # ~2%/month baseline overhaul rate
        for month in all_months(as_of):
            seasonal = 1.25 if month.month in (6, 7, 8, 9) else 1.0
            wagons_due = max(0, round(rng.gauss(base_rate * seasonal, base_rate * 0.3)))
            rows.append({"depot_code": depot.code, "month": month.isoformat(), "wagons_due": wagons_due})
    return rows
