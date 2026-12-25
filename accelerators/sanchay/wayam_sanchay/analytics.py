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

    # "Has this pair moved" reads qty_raw, not qty_cleaned - demand_profiler's
    # repair_stockout_months() zeroes qty_cleaned during a repaired stockout
    # month even though real demand existed (qty_raw > 0), which is correct
    # for forecasting (cleaned is a model input) but wrong for "is this item
    # moving" (an operational fact). Found via F0.1's sanity check: 120 of
    # 150 qty_cleaned-flagged non-moving pairs had real qty_raw activity.
    recent = _recent_months(conn, non_moving_months)
    qty_by_pair: dict[tuple[str, str], tuple[float, int]] = {}
    if recent:
        placeholders = ",".join("?" * len(recent))
        rows = conn.execute(
            f"SELECT pl_number, depot_code, SUM(qty_raw) AS qty, "
            f"SUM(CASE WHEN qty_raw > 0 THEN 1 ELSE 0 END) AS issue_months "
            f"FROM sanchay_demand_monthly WHERE month IN ({placeholders}) GROUP BY pl_number, depot_code",
            recent,
        )
        qty_by_pair = {(r["pl_number"], r["depot_code"]): (r["qty"], r["issue_months"]) for r in rows}

    last_issue_by_pair: dict[tuple[str, str], str] = {}
    for r in conn.execute("SELECT pl_number, depot_code, MAX(month) AS last_month FROM sanchay_demand_monthly WHERE qty_raw > 0 GROUP BY pl_number, depot_code"):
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


def rollup_consumption(conn: sqlite3.Connection, as_of: dt.date, policy: dict) -> int:
    """A3: monthly issues value by family (overall, depot_code NULL) and
    by family x depot, over the full 36-month history."""
    rows = conn.execute(
        "SELECT d.month AS month, i.family AS family, d.depot_code AS depot_code, "
        "SUM(d.qty_cleaned) AS qty, SUM(d.qty_cleaned * i.unit_rate_rs) AS value "
        "FROM sanchay_demand_monthly d JOIN sanchay_items i ON i.pl_number = d.pl_number "
        "GROUP BY d.month, i.family, d.depot_code"
    ).fetchall()

    by_family_month: dict[tuple[str, str], list[float]] = {}
    out_rows = []
    for r in rows:
        out_rows.append((r["family"], r["depot_code"], r["month"], r["qty"], r["value"]))
        agg_key = (r["family"], r["month"])
        agg = by_family_month.setdefault(agg_key, [0.0, 0.0])
        agg[0] += r["qty"]
        agg[1] += r["value"]
    for (family, month), (qty, value) in by_family_month.items():
        out_rows.append((family, None, month, qty, value))

    conn.execute("DELETE FROM sanchay_an_consumption")
    conn.executemany(
        "INSERT INTO sanchay_an_consumption (family, depot_code, month, qty, value) VALUES (?,?,?,?,?)",
        out_rows,
    )
    conn.commit()
    return len(out_rows)


def rollup_vendors(conn: sqlite3.Connection, as_of: dt.date, policy: dict) -> int:
    """A4: per-vendor scorecard - on-time %, average delay, real lead
    time vs promised, reliability band and a 3-month trend."""
    # Banding uses avg_delay_days, not on_time_pct: the generator always
    # delivers 0-12 days after due_on (never early), and due_on is never
    # before promised_on, so on_time_pct vs promised_on is near-zero for
    # every vendor and can't tell them apart - avg_delay_days does
    # (reliable vendors average ~11 days late, unreliable ~19) - found
    # while building this rollup, logged in CONTRACT-GAPS.md.
    good_max_days, poor_min_days = policy["analytics_thresholds"]["vendor_band_avg_delay_days"]["value"]

    last_receipt_by_po: dict[str, tuple[str, float]] = {}
    for r in conn.execute("SELECT po_no, MAX(received_on) AS last_received, SUM(qty) AS received_qty FROM sanchay_an_receipts GROUP BY po_no"):
        last_receipt_by_po[r["po_no"]] = (r["last_received"], r["received_qty"])

    items_by_pl = {r["pl_number"]: r["unit_rate_rs"] for r in conn.execute("SELECT pl_number, unit_rate_rs FROM sanchay_items")}
    order_rows = [dict(r) for r in conn.execute("SELECT po_no, pl_number, vendor_name, qty, ordered_on, promised_on FROM sanchay_orders")]
    vendor_groups = {r["name"]: r["vendor_group"] for r in conn.execute("SELECT name, vendor_group FROM sanchay_vendors")}

    by_vendor: dict[str, dict] = {}
    for o in order_rows:
        v = by_vendor.setdefault(o["vendor_name"], {"orders": 0, "value": 0.0, "delays": [], "real_lts": [], "monthly": {}})
        v["orders"] += 1
        v["value"] += o["qty"] * items_by_pl.get(o["pl_number"], 0.0)
        receipt = last_receipt_by_po.get(o["po_no"])
        if receipt is None:
            continue
        last_received, _qty = receipt
        delay_days = (dt.date.fromisoformat(last_received) - dt.date.fromisoformat(o["promised_on"])).days
        real_lt = (dt.date.fromisoformat(last_received) - dt.date.fromisoformat(o["ordered_on"])).days
        v["delays"].append(delay_days)
        v["real_lts"].append(real_lt)
        order_month = o["ordered_on"][:7]
        v["monthly"].setdefault(order_month, []).append(delay_days <= 0)

    out_rows = []
    for vendor_name, v in by_vendor.items():
        delivered = v["delays"]
        on_time_pct = (sum(1 for d in delivered if d <= 0) / len(delivered)) if delivered else 0.0
        avg_delay = (sum(delivered) / len(delivered)) if delivered else 0.0
        avg_real_lt = (sum(v["real_lts"]) / len(v["real_lts"])) if v["real_lts"] else 0.0
        band = "Good" if avg_delay <= good_max_days else ("Poor" if avg_delay > poor_min_days else "Watch")

        months_sorted = sorted(v["monthly"])
        recent3 = [on_time for m in months_sorted[-3:] for on_time in v["monthly"][m]]
        prior3 = [on_time for m in months_sorted[-6:-3] for on_time in v["monthly"][m]]
        recent_pct = (sum(recent3) / len(recent3)) if recent3 else 0.0
        prior_pct = (sum(prior3) / len(prior3)) if prior3 else 0.0
        trend_pct = recent_pct - prior_pct if (recent3 and prior3) else 0.0

        out_rows.append((
            vendor_name, vendor_groups.get(vendor_name, ""), v["orders"], v["value"],
            on_time_pct, avg_delay, avg_real_lt, band, trend_pct,
        ))

    conn.execute("DELETE FROM sanchay_an_vendors")
    conn.executemany(
        "INSERT INTO sanchay_an_vendors (vendor_name, vendor_group, orders_count, value, on_time_pct, "
        "avg_delay_days, avg_real_lead_time_days, band, trend_pct) VALUES (?,?,?,?,?,?,?,?,?)",
        out_rows,
    )
    conn.commit()
    return len(out_rows)


_AGEING_BUCKETS = ((30, "0-30"), (60, "31-60"), (90, "61-90"))


def _ageing_bucket(days_late: int) -> str:
    if days_late <= 0:
        return "current"
    for edge, label in _AGEING_BUCKETS:
        if days_late <= edge:
            return label
    return "90+"


def rollup_orders(conn: sqlite3.Connection, as_of: dt.date, policy: dict) -> int:
    """A5: every open order with its ageing bucket and the gap against
    that pair's days of cover."""
    items_by_pl = {r["pl_number"]: r["unit_rate_rs"] for r in conn.execute("SELECT pl_number, unit_rate_rs FROM sanchay_items")}
    cover_by_pair = {
        (r["pl_number"], r["depot_code"]): r["days_of_cover"]
        for r in conn.execute("SELECT pl_number, depot_code, days_of_cover FROM sanchay_stock_policy")
    }

    out_rows = []
    for o in conn.execute("SELECT po_no, pl_number, depot_code, vendor_name, qty, due_on FROM sanchay_orders WHERE status = 'open'"):
        due_on = dt.date.fromisoformat(o["due_on"])
        days_late = max(0, (as_of - due_on).days)
        bucket = _ageing_bucket(days_late)
        value = o["qty"] * items_by_pl.get(o["pl_number"], 0.0)
        cover = cover_by_pair.get((o["pl_number"], o["depot_code"]))
        gap_days = ((due_on - as_of).days - cover) if cover is not None else None
        out_rows.append((o["po_no"], o["pl_number"], o["depot_code"], o["vendor_name"], o["due_on"], days_late, bucket, value, gap_days))

    conn.execute("DELETE FROM sanchay_an_orders")
    conn.executemany(
        "INSERT INTO sanchay_an_orders (po_no, pl_number, depot_code, vendor_name, due_on, days_late, bucket, value, gap_days) "
        "VALUES (?,?,?,?,?,?,?,?,?)",
        out_rows,
    )
    conn.commit()
    return len(out_rows)


def rollup_impact(conn: sqlite3.Connection, as_of: dt.date, policy: dict) -> int:
    """A6: every decided proposal with its decide time, value and week,
    for the funnel/reasons/by-depot sections."""
    items_by_pl = {r["pl_number"]: r["unit_rate_rs"] for r in conn.execute("SELECT pl_number, unit_rate_rs FROM sanchay_items")}
    pattern_by_pair = {(r["pl_number"], r["depot_code"]): r["pattern"] for r in conn.execute("SELECT pl_number, depot_code, pattern FROM sanchay_item_depot")}

    out_rows = []
    for p in conn.execute("SELECT id, pl_number, depot_code, demand_qty, status, created_at, decided_at FROM sanchay_proposal WHERE status != 'pending'"):
        created = dt.datetime.fromisoformat(p["created_at"]) if "T" in p["created_at"] else dt.datetime.combine(dt.date.fromisoformat(p["created_at"]), dt.time.min)
        decided = dt.datetime.fromisoformat(p["decided_at"])
        if decided.tzinfo is not None and created.tzinfo is None:
            created = created.replace(tzinfo=decided.tzinfo)
        decide_seconds = (decided - created).total_seconds()
        value = p["demand_qty"] * items_by_pl.get(p["pl_number"], 0.0)
        decided_week = decided.strftime("%G-W%V")
        out_rows.append((
            p["id"], p["depot_code"], pattern_by_pair.get((p["pl_number"], p["depot_code"])),
            p["status"], decide_seconds, value, decided_week,
        ))

    conn.execute("DELETE FROM sanchay_an_impact")
    conn.executemany(
        "INSERT INTO sanchay_an_impact (proposal_id, depot_code, pattern, status, decide_seconds, value, decided_week) "
        "VALUES (?,?,?,?,?,?,?)",
        out_rows,
    )
    conn.commit()
    return len(out_rows)


def run_analytics_rollup(conn: sqlite3.Connection, as_of: dt.date, policy: dict) -> dict[str, int]:
    """Calls every page's rollup in order. Called after every weekly run
    (not a new @step - a plain post-run function call) and by
    POST /sanchay/analytics/refresh."""
    return {
        "inventory": rollup_inventory(conn, as_of, policy),
        "abc_ved": rollup_abc_ved(conn, as_of, policy),
        "consumption": rollup_consumption(conn, as_of, policy),
        "vendors": rollup_vendors(conn, as_of, policy),
        "orders": rollup_orders(conn, as_of, policy),
        "impact": rollup_impact(conn, as_of, policy),
    }
