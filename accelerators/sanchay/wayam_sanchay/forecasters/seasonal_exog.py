"""Fleet and overhaul exogenous features for the Seasonal model (Board 4
S4R.06): wagons_based per depot/month, and how many wagons are due for
overhaul this month and the next two. `rakes_examined` isn't a column
the generator produces - see CONTRACT-GAPS.md.
"""

from __future__ import annotations

import csv
import datetime as dt
from pathlib import Path

EXOG_FEATURE_NAMES = ["wagons_based", "overhaul_due_0", "overhaul_due_1", "overhaul_due_2"]


def _next_month(month: dt.date, k: int) -> dt.date:
    total = month.year * 12 + (month.month - 1) + k
    return dt.date(total // 12, total % 12 + 1, 1)


def load_fleet_holdings(data_dir: Path) -> dict[tuple[str, dt.date], float]:
    path = data_dir / "fleet_holdings.csv"
    out: dict[tuple[str, dt.date], float] = {}
    with path.open(newline="") as f:
        for row in csv.DictReader(f):
            out[(row["depot_code"], dt.date.fromisoformat(row["month"]))] = float(row["wagons_based"])
    return out


def load_overhaul_schedule(data_dir: Path) -> dict[tuple[str, dt.date], float]:
    path = data_dir / "overhaul_schedule.csv"
    out: dict[tuple[str, dt.date], float] = {}
    with path.open(newline="") as f:
        for row in csv.DictReader(f):
            out[(row["depot_code"], dt.date.fromisoformat(row["month"]))] = float(row["wagons_due"])
    return out


def exog_row(
    depot: str, month: dt.date, fleet: dict[tuple[str, dt.date], float], overhaul: dict[tuple[str, dt.date], float],
) -> list[float]:
    """[wagons_based, overhaul due this month, +1 month, +2 months],
    0.0 for any month outside the loaded schedule's range (e.g. the
    tail of a 12-month forecast horizon past the last planned month)."""
    wagons_based = fleet.get((depot, month), 0.0)
    due = [overhaul.get((depot, _next_month(month, k)), 0.0) for k in range(3)]
    return [wagons_based, *due]
