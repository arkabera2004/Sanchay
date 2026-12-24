"""Analytics rollup (docs/sanchay/analytics/DESIGN.md): one pure function
per A1-A6 page, each reading the base sanchay_* tables and writing its own
sanchay_an_* table. Called after every weekly run and by POST
/sanchay/analytics/refresh - never inline from a GET endpoint, so the
endpoints themselves only ever read already-computed rows.
"""

from __future__ import annotations

import datetime as dt
import sqlite3

RECENT_MONTHS_FOR_CONSUMPTION = 12


def _recent_months(conn: sqlite3.Connection, n: int) -> list[str]:
    return [r["month"] for r in conn.execute("SELECT DISTINCT month FROM sanchay_demand_monthly ORDER BY month DESC LIMIT ?", (n,))]


def _months_between(earlier: str, later: str) -> int:
    e, l = dt.date.fromisoformat(earlier), dt.date.fromisoformat(later)
    return (l.year - e.year) * 12 + (l.month - e.month)


def rollup_inventory(conn: sqlite3.Connection, as_of: dt.date, policy: dict) -> int:
    """A1: per-pair stock value, surplus/non-moving value, and a band for
    the healthy/at-risk/surplus/non-moving split."""
    non_moving_months = policy["analytics_thresholds"]["non_moving_months"]["value"]
    max_cover_by_crit = policy["max_cover_days_by_criticality"]

    recent = _recent_months(conn, non_moving_months)
    qty_by_pair: dict[tuple[str, str], tuple[float, int]] = {}
    if recent:
        placeholders = ",".join("?" * len(recent))
        rows = conn.execute(
            f"SELECT pl_number, depot_code, SUM(qty_cleaned) AS qty, "
            f"SUM(CASE WHEN qty_cleaned > 0 THEN 1 ELSE 0 END) AS issue_months "
            f"FROM sanchay_demand_monthly WHERE month IN ({placeholders}) GROUP BY pl_number, depot_code",
            recent,
        )
        qty_by_pair = {(r["pl_number"], r["depot_code"]): (r["qty"], r["issue_months"]) for r in rows}

    last_issue_by_pair: dict[tuple[str, str], str] = {}
    for r in conn.execute("SELECT pl_number, depot_code, MAX(month) AS last_month FROM sanchay_demand_monthly WHERE qty_cleaned > 0 GROUP BY pl_number, depot_code"):
        if r["last_month"]:
            last_issue_by_pair[(r["pl_number"], r["depot_code"])] = r["last_month"]

    policy_rows = [dict(r) for r in conn.execute("SELECT * FROM sanchay_stock_policy")]
    items_by_pl = {r["pl_number"]: dict(r) for r in conn.execute("SELECT pl_number, criticality, unit_rate_rs FROM sanchay_items")}

    below_reorder_depots: dict[str, list[str]] = {}
    for r in policy_rows:
        if r["on_hand"] < r["reorder_point"]:
            below_reorder_depots.setdefault(r["pl_number"], []).append(r["depot_code"])

    as_of_month = as_of.replace(day=1).isoformat()
    out_rows = []
    for r in policy_rows:
        key = (r["pl_number"], r["depot_code"])
        item = items_by_pl.get(r["pl_number"], {})
        unit_rate = item.get("unit_rate_rs", 0.0)
        max_cover = max_cover_by_crit.get(item.get("criticality", "desirable"), {}).get("value", 90)

        stock_value = r["on_hand"] * unit_rate
        surplus_qty = max(0.0, r["on_hand"] - max_cover * r["daily_rate"])
        surplus_value = surplus_qty * unit_rate

        qty_12mo, issue_months = qty_by_pair.get(key, (0.0, 0))
        non_moving = r["on_hand"] > 0 and qty_12mo <= 0
        non_moving_value = stock_value if non_moving else 0.0

        last_issue = last_issue_by_pair.get(key)
        months_since_last_issue = _months_between(last_issue, as_of_month) if last_issue else None

        if r["is_exception"]:
            band = "at_risk"
        elif non_moving:
            band = "non_moving"
        elif surplus_value > 0:
            band = "surplus"
        else:
            band = "healthy"

        needy = next((d for d in sorted(below_reorder_depots.get(r["pl_number"], [])) if d != r["depot_code"]), None)

        out_rows.append((
            r["pl_number"], r["depot_code"], stock_value, surplus_value, non_moving_value,
            months_since_last_issue, issue_months, band, needy,
        ))

    conn.execute("DELETE FROM sanchay_an_inventory")
    conn.executemany(
        "INSERT INTO sanchay_an_inventory (pl_number, depot_code, stock_value, surplus_value, "
        "non_moving_value, months_since_last_issue, issue_months_12mo, band, needy_depot) "
        "VALUES (?,?,?,?,?,?,?,?,?)",
        out_rows,
    )
    conn.commit()
    return len(out_rows)


def rollup_abc_ved(conn: sqlite3.Connection, as_of: dt.date, policy: dict) -> int:
    """A2: ABC class by trailing-12-month consumption value, VED class
    from criticality."""
    a_cut, b_cut = policy["analytics_thresholds"]["abc_split"]["value"]
    recent = _recent_months(conn, RECENT_MONTHS_FOR_CONSUMPTION)

    value_by_pl: dict[str, float] = {}
    if recent:
        placeholders = ",".join("?" * len(recent))
        rows = conn.execute(
            f"SELECT d.pl_number AS pl_number, SUM(d.qty_cleaned * i.unit_rate_rs) AS value "
            f"FROM sanchay_demand_monthly d JOIN sanchay_items i ON i.pl_number = d.pl_number "
            f"WHERE d.month IN ({placeholders}) GROUP BY d.pl_number",
            recent,
        )
        value_by_pl = {r["pl_number"]: r["value"] or 0.0 for r in rows}

    criticality_by_pl = {r["pl_number"]: r["criticality"] for r in conn.execute("SELECT pl_number, criticality FROM sanchay_items")}
    ved_by_criticality = {"safety": "V", "vital": "V", "essential": "E", "desirable": "D"}

    total_value = sum(value_by_pl.values()) or 1.0
    ranked = sorted(value_by_pl.items(), key=lambda kv: -kv[1])

    out_rows = []
    cumulative = 0.0
    for pl_number, value in ranked:
        cumulative += value
        share_so_far = cumulative / total_value
        abc = "A" if share_so_far <= a_cut else ("B" if share_so_far <= b_cut else "C")
        ved = ved_by_criticality.get(criticality_by_pl.get(pl_number, "desirable"), "D")
        out_rows.append((pl_number, abc, ved, value, value / total_value))

    conn.execute("DELETE FROM sanchay_an_abc_ved")
    conn.executemany(
        "INSERT INTO sanchay_an_abc_ved (pl_number, abc_class, ved_class, annual_value, value_share) VALUES (?,?,?,?,?)",
        out_rows,
    )
    conn.commit()
    return len(out_rows)
