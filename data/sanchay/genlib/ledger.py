"""Splits each pair-month's total into daily issue notes (Board 5 S2.10),
and a separate 12-month UDM daily ledger (S2.14) used for near-term shift
detection — issue/return/transfer rows at the depot counter.
"""

from __future__ import annotations

import calendar
import datetime as dt
import random

EARLY_WEEK_WEIGHT = [0.24, 0.22, 0.20, 0.16, 0.12, 0.03, 0.03]  # Mon..Sun


def _business_days(month: dt.date) -> list[dt.date]:
    n_days = calendar.monthrange(month.year, month.month)[1]
    return [dt.date(month.year, month.month, d) for d in range(1, n_days + 1)]


def _weighted_days(rng: random.Random, month: dt.date, n: int) -> list[dt.date]:
    days = _business_days(month)
    weights = [EARLY_WEEK_WEIGHT[d.weekday()] for d in days]
    return rng.choices(days, weights=weights, k=n)


def split_monthly_to_issues(
    rng: random.Random,
    series: dict[tuple[str, str], list[float]],
    patterns: dict[tuple[str, str], str],
    months: list[dt.date],
) -> list[dict]:
    rows = []
    for key, values in series.items():
        pl, depot = key
        pattern = patterns[key]
        for month, qty in zip(months, values, strict=True):
            if qty <= 0:
                continue
            if pattern == "Lumpy":
                n_events = 1
            else:
                n_events = max(1, min(25, round(1 + 0.72 * (qty**0.5))))
            event_days = sorted(_weighted_days(rng, month, n_events))
            shares = [rng.random() + 0.2 for _ in range(n_events)]
            total_share = sum(shares)
            remaining = qty
            for i, (day, share) in enumerate(zip(event_days, shares, strict=True)):
                part = round(qty * share / total_share) if i < n_events - 1 else round(remaining)
                remaining -= part
                if part <= 0:
                    continue
                late = rng.random() < 0.02
                posted_on = day + dt.timedelta(days=rng.randint(3, 20)) if late else day
                rows.append({
                    "pl_number": pl, "depot_code": depot, "date": day.isoformat(),
                    "posted_on": posted_on.isoformat(), "qty": part, "late_posting": late,
                })
    return rows


def _partial_current_month_rows(
    rng: random.Random, series: dict[tuple[str, str], list[float]], months: list[dt.date], as_of: dt.date,
) -> list[dict]:
    """UDM history runs through the day before `as_of` (Board 5), not just
    complete months - this scales the last complete month's own level down
    to the days elapsed so far in `as_of`'s month and splits that onto
    those days."""
    last_month = months[-1]
    days_in_last_month = calendar.monthrange(last_month.year, last_month.month)[1]
    current_month_start = dt.date(as_of.year, as_of.month, 1)
    n_days = (as_of - current_month_start).days
    if n_days <= 0:
        return []

    rows = []
    for (pl, depot), values in series.items():
        qty = values[-1] * n_days / days_in_last_month
        if qty <= 0:
            continue
        n_events = max(1, min(n_days, round(1 + 1.4 * (qty**0.5))))
        offsets = sorted(rng.sample(range(n_days), min(n_events, n_days)))
        shares = [rng.random() + 0.2 for _ in range(len(offsets))]
        total_share = sum(shares)
        remaining = qty
        for i, (offset, share) in enumerate(zip(offsets, shares, strict=True)):
            part = round(qty * share / total_share) if i < len(offsets) - 1 else round(remaining)
            remaining -= part
            if part <= 0:
                continue
            day = current_month_start + dt.timedelta(days=offset)
            rows.append({"pl_number": pl, "depot_code": depot, "date": day.isoformat(), "kind": "issue", "qty": part})
    return rows


def build_udm_ledger(
    rng: random.Random, series: dict[tuple[str, str], list[float]], months: list[dt.date], as_of: dt.date | None = None,
) -> list[dict]:
    """Last 12 complete months plus the elapsed days of `as_of`'s own
    month, daily, with issue/return/transfer kinds."""
    rows = []
    recent_months = months[-12:]
    for key, values in series.items():
        pl, depot = key
        recent_values = values[-12:]
        for month, qty in zip(recent_months, recent_values, strict=True):
            if qty <= 0:
                continue
            n_events = max(1, min(28, round(1 + 1.4 * (qty**0.5))))
            event_days = sorted(_weighted_days(rng, month, n_events))
            shares = [rng.random() + 0.2 for _ in range(n_events)]
            total_share = sum(shares)
            remaining = qty
            for i, (day, share) in enumerate(zip(event_days, shares, strict=True)):
                part = round(qty * share / total_share) if i < n_events - 1 else round(remaining)
                remaining -= part
                if part <= 0:
                    continue
                kind = "issue"
                if rng.random() < 0.03:
                    kind = "return"
                    part = -abs(part)
                elif rng.random() < 0.02:
                    kind = rng.choice(["transfer_in", "transfer_out"])
                    part = part if kind == "transfer_in" else -part
                rows.append({"pl_number": pl, "depot_code": depot, "date": day.isoformat(), "kind": kind, "qty": part})

    if as_of is not None:
        rows.extend(_partial_current_month_rows(rng, series, months, as_of))
    return rows
