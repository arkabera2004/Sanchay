"""Month-list helpers. 36 history months + 12 planned-ahead months, per depot."""

from __future__ import annotations

import datetime as dt

HISTORY_MONTHS = 36
FUTURE_MONTHS = 12


def _add_months(d: dt.date, n: int) -> dt.date:
    total = d.year * 12 + (d.month - 1) + n
    return dt.date(total // 12, total % 12 + 1, 1)


def history_months(as_of: dt.date) -> list[dt.date]:
    """The 36 complete months ending the month before as_of's month."""
    start_of_current = dt.date(as_of.year, as_of.month, 1)
    return [_add_months(start_of_current, -n) for n in range(HISTORY_MONTHS, 0, -1)]


def future_months(as_of: dt.date) -> list[dt.date]:
    """The 12 months ahead, starting with as_of's own month."""
    start_of_current = dt.date(as_of.year, as_of.month, 1)
    return [_add_months(start_of_current, n) for n in range(FUTURE_MONTHS)]


def all_months(as_of: dt.date) -> list[dt.date]:
    return history_months(as_of) + future_months(as_of)
