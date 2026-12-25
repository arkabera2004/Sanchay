"""F0.1 - independent sanity check for A1's headline numbers, computed
straight from data/sanchay's CSVs with plain pandas (no import of
analytics.py), so a bug shared between the rollup and this script can't
hide. Run: python scripts/analytics_sanity.py
"""

from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd

DATA_DIR = Path(__file__).parent.parent / "data" / "sanchay"
DB_PATH = Path(__file__).parent.parent / "var" / "sanchay.db"

MAX_COVER_DAYS = {"safety": 180, "vital": 150, "essential": 120, "desirable": 90}


def main() -> None:
    items = pd.read_csv(DATA_DIR / "items.csv")
    rate = items.set_index("pl_number")["unit_rate_rs"]
    criticality = items.set_index("pl_number")["criticality"]

    monthend = pd.read_csv(DATA_DIR / "imms_stock_monthend.csv")
    issues = pd.read_csv(DATA_DIR / "imms_issues.csv")
    stock_today = pd.read_csv(DATA_DIR / "imms_stock_today.csv")

    months_sorted = sorted(monthend["month"].unique())
    recent12 = months_sorted[-12:]

    # Stock value - point in time (stock_today, what on_hand means "right now")
    stock_today = stock_today.copy()
    stock_today["value"] = stock_today["on_hand"] * stock_today["pl_number"].map(rate)
    csv_stock_value = stock_today["value"].sum()

    # 12mo consumption value - straight from raw issues, not the cleaned/
    # repaired/capped sanchay_demand_monthly the API reads (expect a small,
    # single-digit-percent difference from that cleaning, not an order of
    # magnitude).
    issues = issues.copy()
    issues["month"] = issues["date"].str[:7] + "-01"
    cons12 = issues[issues["month"].isin(recent12)].copy()
    cons12["value"] = cons12["qty"] * cons12["pl_number"].map(rate)
    csv_consumption_value = cons12["value"].sum()

    # Average month-end stock value over the same 12 months (the
    # denominator stock turns actually uses - NOT the point-in-time
    # stock_value above, which is a different, larger number by
    # definition since it's "right now" rather than a 12-month average).
    me12 = monthend[monthend["month"].isin(recent12)].copy()
    me12["value"] = me12["on_hand"] * me12["pl_number"].map(rate)
    csv_avg_month_end_value = me12.groupby("month")["value"].sum().mean()
    csv_turns = csv_consumption_value / csv_avg_month_end_value

    # Surplus / non-moving need daily_rate and days_of_cover, which are
    # forecaster outputs, not raw CSV fields - read from the DB (not a
    # CSV) but still independent of analytics.py's own rollup code.
    conn = sqlite3.connect(DB_PATH)
    sp = pd.read_sql("SELECT pl_number, depot_code, on_hand, daily_rate FROM sanchay_stock_policy", conn)
    conn.close()
    sp["unit_rate"] = sp["pl_number"].map(rate)
    sp["max_cover"] = sp["pl_number"].map(criticality).map(MAX_COVER_DAYS)
    sp["surplus_qty"] = (sp["on_hand"] - sp["max_cover"] * sp["daily_rate"]).clip(lower=0)
    sp["surplus_value"] = sp["surplus_qty"] * sp["unit_rate"]
    csv_surplus_value = sp["surplus_value"].sum()

    issue_months_by_pair = issues[issues["month"].isin(recent12)].groupby(["pl_number", "depot_code"])["qty"].sum()
    sp_idx = sp.set_index(["pl_number", "depot_code"])
    had_issue = issue_months_by_pair.reindex(sp_idx.index, fill_value=0) > 0
    sp_idx["non_moving_value"] = sp_idx["on_hand"] * sp_idx["unit_rate"]
    csv_non_moving_value = sp_idx.loc[~had_issue.values, "non_moving_value"][sp_idx.loc[~had_issue.values, "on_hand"] > 0].sum()

    rows = [
        ("Stock value (point-in-time, stock_today)", csv_stock_value, "API's stock_value"),
        ("12-month consumption value (raw issues)", csv_consumption_value, "API's issues_value_12mo / ABC total"),
        ("Average month-end stock value (12mo)", csv_avg_month_end_value, "stock_turns' own denominator"),
        ("Stock turns (consumption / avg stock)", csv_turns, "API's stock_turns"),
        ("Surplus value (on_hand - max_cover*daily_rate, floored at 0)", csv_surplus_value, "API's surplus_value"),
        ("Non-moving value (on_hand>0, 0 issues in 12mo)", csv_non_moving_value, "API's non_moving_value"),
    ]
    for label, value, api_label in rows:
        print(f"{label}: {value:,.2f}  ({api_label})")


if __name__ == "__main__":
    main()
