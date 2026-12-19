from wayam_sanchay.store import DB_PATH, get_connection, reset_schema


def setup_function():
    if DB_PATH.exists():
        DB_PATH.unlink()


def test_schema_creates_every_sanchay_table():
    conn = get_connection()
    tables = {r["name"] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    conn.close()
    expected = {
        "sanchay_depots", "sanchay_vendors", "sanchay_items", "sanchay_item_depot",
        "sanchay_stock_today", "sanchay_orders", "sanchay_demand_monthly", "sanchay_profile",
        "sanchay_forecast", "sanchay_demand_stats", "sanchay_stock_policy",
        "sanchay_proposal", "sanchay_proposal_option", "sanchay_proposal_reason", "sanchay_proposal_comment",
    }
    assert expected <= tables


def test_reset_schema_clears_data():
    conn = get_connection()
    conn.execute("INSERT INTO sanchay_depots (code, name, division, kind, wagons_based) VALUES ('WD-A', 'x', 'Central', 'wagon depot', 100)")
    conn.commit()
    conn.close()

    reset_schema()

    conn = get_connection()
    count = conn.execute("SELECT COUNT(*) AS n FROM sanchay_depots").fetchone()["n"]
    conn.close()
    assert count == 0
