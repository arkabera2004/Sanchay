"""weekly_run and nightly_cover_check workflows (core.Workflow + @step).
data_intake and demand_profiler are the first two steps (Board 4 steps
1-2); the rest of weekly_run/nightly_cover_check are filled in at Stage 5."""

from __future__ import annotations

import csv
import datetime as dt
from pathlib import Path

from core import Ctx, step
from wayam_sanchay.analysis import DataIntakeError, check_freshness, store_reference_tables
from wayam_sanchay.cleaning import build_monthly_totals, cap_outliers, dedupe_issues, monthly_series_for_range, repair_stockout_months
from wayam_sanchay.profiling import (
    classify_pattern,
    detect_level_shift,
    monthly_seasonal_index,
    months_of_history,
    week_start_dates,
    weekly_net_demand,
)
from wayam_sanchay.store import get_connection

HISTORY_MONTHS = 36


def _history_months(as_of: dt.date, n: int = HISTORY_MONTHS) -> list[dt.date]:
    start = dt.date(as_of.year, as_of.month, 1)
    total = start.year * 12 + (start.month - 1)
    return [dt.date((total - k) // 12, (total - k) % 12 + 1, 1) for k in range(n, 0, -1)]


@step("data_intake")
def data_intake(ctx: Ctx, data_dir: str, as_of: str, **_: object) -> dict:
    data_path = Path(data_dir)
    as_of_date = dt.date.fromisoformat(as_of)
    check_freshness(data_path, as_of_date)
    counts = store_reference_tables(data_path)
    ctx.log("reference tables loaded", **counts)
    return {"data_dir": data_dir, "as_of": as_of, **counts}


@step("demand_profiler")
def demand_profiler(ctx: Ctx, data_dir: str, as_of: str, **_: object) -> dict:
    """Cleans each pair's monthly issue series (dedupe, stockout repair,
    outlier cap), labels its pattern, checks for a recent level shift from
    its UDM ledger, and persists both to sanchay_demand_monthly/profile."""
    data_path = Path(data_dir)
    as_of_date = dt.date.fromisoformat(as_of)
    months = _history_months(as_of_date)

    issues_path = data_path / "imms_issues.csv"
    if not issues_path.exists():
        raise DataIntakeError(f"missing source file: {issues_path.name}")
    with issues_path.open(newline="") as f:
        deduped, n_dropped = dedupe_issues(list(csv.DictReader(f)))
    totals = build_monthly_totals(deduped)

    ledger_by_pair: dict[tuple[str, str], list[dict]] = {}
    ledger_path = data_path / "udm_ledger.csv"
    if ledger_path.exists():
        with ledger_path.open(newline="") as f:
            for row in csv.DictReader(f):
                ledger_by_pair.setdefault((row["pl_number"], row["depot_code"]), []).append(row)

    days_at_zero_by_key: dict[tuple[str, str, str], int] = {}
    monthend_path = data_path / "imms_stock_monthend.csv"
    if monthend_path.exists():
        with monthend_path.open(newline="") as f:
            for row in csv.DictReader(f):
                days_at_zero_by_key[(row["pl_number"], row["depot_code"], row["month"])] = int(row["days_at_zero"])

    conn = get_connection()
    try:
        pairs = conn.execute("SELECT pl_number, depot_code FROM sanchay_item_depot").fetchall()
        for pair in pairs:
            key = (pair["pl_number"], pair["depot_code"])
            raw_series = monthly_series_for_range(totals.get(key, {}), months)
            days_at_zero = [days_at_zero_by_key.get((key[0], key[1], m.isoformat()), 0) for m in months]
            repaired, was_repaired = repair_stockout_months(raw_series, days_at_zero)
            label, adi, cv2, strength = classify_pattern(repaired, months=months)
            capped, was_capped = cap_outliers(repaired, pattern=label)

            for month, raw, cleaned, rep_flag, cap_flag in zip(months, raw_series, capped, was_repaired, was_capped, strict=True):
                conn.execute(
                    "INSERT OR REPLACE INTO sanchay_demand_monthly "
                    "(pl_number, depot_code, month, qty_raw, qty_cleaned, was_stockout_repaired, was_outlier_capped) "
                    "VALUES (?,?,?,?,?,?,?)",
                    (key[0], key[1], month.isoformat(), raw, cleaned, int(rep_flag), int(cap_flag)),
                )

            shift_detected, shift_pct, shift_note = False, 0.0, "no udm_ledger rows for this pair"
            if key in ledger_by_pair:
                weekly = weekly_net_demand(ledger_by_pair[key], as_of_date)
                seasonal_index = monthly_seasonal_index(repaired, months)
                shift_detected, shift_pct, shift_note = detect_level_shift(weekly, week_start_dates(as_of_date), seasonal_index)

            conn.execute(
                "INSERT OR REPLACE INTO sanchay_profile "
                "(pl_number, depot_code, pattern_label, adi, cv2, seasonal_strength, months_of_history, "
                "level_shift_detected, level_shift_pct, level_shift_note) VALUES (?,?,?,?,?,?,?,?,?,?)",
                (
                    key[0], key[1], label, adi if adi != float("inf") else None, cv2, strength,
                    months_of_history(repaired), int(shift_detected), shift_pct, shift_note,
                ),
            )
        conn.commit()
    finally:
        conn.close()

    ctx.log("profiled pairs", profiled=len(pairs), issues_deduped=n_dropped)
    return {"profiled_pairs": len(pairs)}
