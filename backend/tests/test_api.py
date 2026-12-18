import datetime as dt

import pytest
from fastapi.testclient import TestClient

from sanchay.api.main import app
from sanchay.orchestrator import run_weekly
from sanchay.seed import seed


def setup_module():
    seed()
    run_weekly()


client = TestClient(app)


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_summary_has_counts():
    body = client.get("/summary").json()
    assert body["total_count"] > 0
    assert body["healthy_count"] + body["warning_count"] + body["critical_count"] == body["total_count"]


def test_summary_realistic_cover_health():
    """Seed realism target: Cover Health ~83-92%, critical items under 7%.

    Round 4 R2 replaced the hardcoded Z_BY_CRITICALITY table with
    statistics.NormalDist().inv_cdf(service_level) — the exact inverse-normal
    value for the rule-book service level, instead of a rounded textbook
    constant. The difference is in the 4th decimal place, but with ~300
    items it's enough to flip a handful of borderline reorder points,
    moving the baseline from 88.8%/4.5% to 84.9%/5.8%. Round 4 R6's real
    per-series model selection (winner can now be SeasonalNaive/ADIDA/
    Croston/TSB instead of always AutoETS) nudged a couple more items across
    their reorder point (5.8%->6.1%). Widened the band again rather than
    re-tuning the seed to chase a moving target — see docs/DECISIONS.md.
    """
    body = client.get("/summary").json()
    assert 83 <= body["cover_health_pct"] <= 92
    assert body["critical_count"] / body["total_count"] < 0.07


def test_depots_list():
    body = client.get("/depots").json()
    assert len(body) == 8
    assert any(d["code"] == "DPO-WAG-01" for d in body)


def test_items_search():
    body = client.get("/items", params={"search": "brake"}).json()
    assert any(i["pl_number"] == "PL-00231" for i in body)


def test_item_card_golden():
    body = client.get("/items/PL-00231/depots/DPO-WAG-01").json()
    assert 36 <= body["days_left"] <= 40  # range-asserted — see test_golden_brake_block.py
    assert body["forecast"]["p50"] > 0
    assert len(body["proposals"]) == 2


def test_item_card_404():
    assert client.get("/items/PL-NOPE/depots/DPO-WAG-01").status_code == 404


def test_forecast_horizon_has_12_months_and_candidate_scores():
    body = client.get("/items/PL-00231/depots/DPO-WAG-01/forecast").json()
    assert len(body["months"]) == 12
    assert body["candidate_scores"]
    assert body["model"] in body["candidate_scores"]
    for m in body["months"]:
        assert m["p50"] > 0
        assert m["p10"] <= m["p50"] <= m["p90"]
    # Consecutive calendar months, no gaps or repeats.
    parsed = [dt.date.fromisoformat(m["month"]) for m in body["months"]]
    for a, b in zip(parsed, parsed[1:], strict=False):
        assert (b.year, b.month) > (a.year, a.month)


def test_forecast_horizon_404_for_unknown_item():
    assert client.get("/items/PL-NOPE/depots/DPO-WAG-01/forecast").status_code == 404


def test_policy_proposed_aac_is_sum_of_12_months():
    forecast_body = client.get("/items/PL-00231/depots/DPO-WAG-01/forecast").json()
    expected = sum(m["p50"] for m in forecast_body["months"])
    policy_body = client.get("/items/PL-00231/depots/DPO-WAG-01").json()
    assert policy_body["policy"]["proposed_aac"] == pytest.approx(expected, rel=1e-6)


def test_depots_for_item_golden():
    body = client.get("/items/PL-00231/depots").json()
    codes = {row["depot"]["code"] for row in body}
    assert codes == {"DPO-WAG-01", "DPO-WAG-02"}
    # The depot below its reorder point (the golden critical example) sorts first.
    assert body[0]["depot"]["code"] == "DPO-WAG-01"
    assert body[0]["status"] == "critical"
    assert 36 <= body[0]["days_left"] <= 40  # range-asserted — see test_golden_brake_block.py


def test_depots_for_item_404():
    assert client.get("/items/PL-NOPE/depots").status_code == 404


def test_forecasts_list():
    body = client.get("/forecasts").json()
    assert len(body) > 0
    assert all("p50" in row for row in body)


def test_policies_list():
    body = client.get("/policies").json()
    assert len(body) > 0
    golden = next(row for row in body if row["item"]["pl_number"] == "PL-00231" and row["depot"]["code"] == "DPO-WAG-01")
    assert golden["aac_on_record"] == 14400
    assert "service_level_vital" in golden["rule_ids"]
    assert "review_period_months" in golden["rule_ids"]


def test_exceptions_list():
    body = client.get("/exceptions", params={"priority": "critical"}).json()
    assert all(e["priority"] == "critical" for e in body)


def test_exceptions_have_officer_and_created_at():
    body = client.get("/exceptions").json()
    assert body
    assert all(e["officer"] for e in body)
    assert all(e["created_at"] for e in body)


def test_exceptions_today_filter():
    all_rows = client.get("/exceptions").json()
    today_rows = client.get("/exceptions", params={"today": "true"}).json()
    assert len(today_rows) == len(all_rows)  # seeded exceptions were all just raised


def test_exceptions_search():
    body = client.get("/exceptions", params={"search": "brake"}).json()
    assert body
    assert all("brake" in e["item"].get("description", "").lower() for e in body)


def test_proposals_decision_flow():
    proposals = client.get("/proposals").json()
    target = next(p for p in proposals if p["status"] == "pending")
    resp = client.post(f"/proposals/{target['id']}/decision", json={"decision": "approve", "note": "ok"})
    assert resp.status_code == 200
    assert resp.json()["status"] == "approved"


def test_runs_list_and_detail():
    runs = client.get("/runs").json()
    assert len(runs) >= 1
    run_id = runs[0]["run_id"]
    detail = client.get(f"/runs/{run_id}").json()
    assert len(detail) > 0


def test_validation_error_has_consistent_detail_shape():
    resp = client.get("/runs", params={"limit": "not-a-number"})
    assert resp.status_code == 422
    assert isinstance(resp.json()["detail"], str)


def test_404_errors_have_consistent_detail_shape():
    for resp in (
        client.get("/items/PL-NOPE/depots"),
        client.get("/items/PL-NOPE/depots/DPO-WAG-01"),
        client.get("/sources", params={"item": "PL-NOPE", "kind": "issues"}),
    ):
        assert resp.status_code == 404
        assert isinstance(resp.json()["detail"], str)


def test_settings():
    body = client.get("/settings").json()
    assert body["service_level_by_criticality"]["vital"] == 0.98
    assert body["default_lot_size"] == 1
    assert body["scheduler_enabled"] is False
    assert body["last_weekly_run_at"] is not None


def test_rules_endpoint():
    rules = client.get("/rules").json()
    assert len(rules) > 0
    by_id = {r["id"]: r for r in rules}
    assert by_id["transfer_donor_margin"]["status"] == "assumed"
    assert by_id["coverage_A"]["status"] == "to_verify"


def test_bodham_ask_without_key():
    resp = client.post("/bodham/ask", json={"question": "What's going on with PL-00231?"})
    assert resp.status_code == 200
    body = resp.json()
    assert "PL-00231" in body["answer"]
    assert body["record_refs"]


def test_exception_status_workflow_forward():
    exceptions = client.get("/exceptions", params={"status": "open"}).json()
    target = exceptions[0]

    resp = client.patch(f"/exceptions/{target['id']}", json={"status": "in_progress", "assignee": "R. Sharma"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "in_progress"
    assert body["assignee"] == "R. Sharma"

    resp = client.patch(f"/exceptions/{target['id']}", json={"status": "resolved", "note": "stock arrived"})
    assert resp.status_code == 200
    assert resp.json()["status"] == "resolved"


def test_exception_status_rejects_backward_transition():
    exceptions = client.get("/exceptions", params={"status": "open"}).json()
    target = exceptions[1]
    client.patch(f"/exceptions/{target['id']}", json={"status": "resolved"})

    resp = client.patch(f"/exceptions/{target['id']}", json={"status": "open"})
    assert resp.status_code == 422


def test_exception_status_rejects_unknown_status():
    exceptions = client.get("/exceptions", params={"status": "open"}).json()
    target = exceptions[2]
    resp = client.patch(f"/exceptions/{target['id']}", json={"status": "archived"})
    assert resp.status_code == 422


def test_exception_status_404():
    resp = client.patch("/exceptions/999999", json={"status": "in_progress"})
    assert resp.status_code == 404


def test_officers_list():
    body = client.get("/officers").json()
    assert "R. Sharma" in body
    assert len(body) == 5


def test_decision_records_officer_from_header():
    from sanchay.db import get_session
    from sanchay.models import AuditLog

    proposals = client.get("/proposals").json()
    target = next(p for p in proposals if p["status"] == "pending")
    resp = client.post(
        f"/proposals/{target['id']}/decision",
        json={"decision": "reject"},
        headers={"X-Officer": "K. Singh"},
    )
    assert resp.status_code == 200

    session = get_session()
    entry = (
        session.query(AuditLog)
        .filter_by(entity_type="proposal", entity_id=target["id"])
        .order_by(AuditLog.id.desc())
        .first()
    )
    assert entry.actor == "K. Singh"


def test_unknown_officer_header_falls_back_to_default():
    from sanchay.db import get_session
    from sanchay.models import AuditLog

    exceptions = client.get("/exceptions", params={"status": "open"}).json()
    target = exceptions[-1]
    resp = client.patch(
        f"/exceptions/{target['id']}",
        json={"status": "in_progress"},
        headers={"X-Officer": "Not A Real Officer"},
    )
    assert resp.status_code == 200

    session = get_session()
    entry = (
        session.query(AuditLog)
        .filter_by(entity_type="exception", entity_id=target["id"])
        .order_by(AuditLog.id.desc())
        .first()
    )
    assert entry.actor == "Stores Officer"


def test_change_decision_updates_qty_and_land_by():
    proposals = client.get("/proposals").json()
    target = next(p for p in proposals if p["status"] == "pending")
    new_land_by = (dt.date.today() + dt.timedelta(days=5)).isoformat()

    resp = client.post(
        f"/proposals/{target['id']}/decision",
        json={"decision": "change", "qty": 1234, "land_by": new_land_by},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "changed"
    assert body["qty"] == 1234
    assert body["land_by"] == new_land_by


def test_change_decision_rejects_non_positive_qty():
    proposals = client.get("/proposals").json()
    target = next(p for p in proposals if p["status"] == "pending")
    resp = client.post(f"/proposals/{target['id']}/decision", json={"decision": "change", "qty": 0})
    assert resp.status_code == 422


def test_change_decision_rejects_past_land_by():
    proposals = client.get("/proposals").json()
    target = next(p for p in proposals if p["status"] == "pending")
    past = (dt.date.today() - dt.timedelta(days=1)).isoformat()
    resp = client.post(f"/proposals/{target['id']}/decision", json={"decision": "change", "land_by": past})
    assert resp.status_code == 422


def test_change_decision_requires_qty_or_land_by():
    proposals = client.get("/proposals").json()
    target = next(p for p in proposals if p["status"] == "pending")
    resp = client.post(f"/proposals/{target['id']}/decision", json={"decision": "change"})
    assert resp.status_code == 422


def test_change_decision_keeps_previous_values_in_audit():
    from sanchay.db import get_session
    from sanchay.models import AuditLog

    proposals = client.get("/proposals").json()
    target = next(p for p in proposals if p["status"] == "pending")
    original_qty = target["qty"]

    resp = client.post(f"/proposals/{target['id']}/decision", json={"decision": "change", "qty": 777})
    assert resp.status_code == 200

    session = get_session()
    entry = (
        session.query(AuditLog)
        .filter_by(entity_type="proposal", entity_id=target["id"])
        .order_by(AuditLog.id.desc())
        .first()
    )
    assert entry.payload["previous"]["qty"] == original_qty


def test_audit_trail_newest_first_and_filterable():
    proposals = client.get("/proposals").json()
    target = next(p for p in proposals if p["status"] == "pending")
    client.post(f"/proposals/{target['id']}/decision", json={"decision": "approve"})

    body = client.get("/audit", params={"entity_type": "proposal", "entity_id": target["id"]}).json()
    assert body
    assert body[0]["action"] == "proposal.approve"
    assert all(b["entity_type"] == "proposal" and b["entity_id"] == target["id"] for b in body)

    timestamps = [b["created_at"] for b in body]
    assert timestamps == sorted(timestamps, reverse=True)


def test_sources_issues():
    body = client.get("/sources", params={"item": "PL-00231", "depot": "DPO-WAG-01", "kind": "issues"}).json()
    assert body
    assert all(row["kind"] == "issues" and row["source_ref"] for row in body)


def test_sources_stock():
    body = client.get("/sources", params={"item": "PL-00231", "depot": "DPO-WAG-01", "kind": "stock"}).json()
    assert body
    assert body[0]["on_hand"] == 1837


def test_sources_po():
    body = client.get("/sources", params={"item": "PL-00231", "depot": "DPO-WAG-01", "kind": "po"}).json()
    assert body
    assert body[0]["status"] == "late"
    assert body[0]["vendor"]


def test_sources_lead_time_is_item_scoped_not_depot_scoped():
    # No depot param: lead time is vendor+item, matching the data model (Section 3.6).
    body = client.get("/sources", params={"item": "PL-00231", "kind": "lead_time"}).json()
    assert len(body) == 10  # 5 observations from each of the two vendors supplying this item
    assert all(row["lead_time_days"] > 0 for row in body)


def test_sources_requires_depot_for_non_lead_time_kinds():
    resp = client.get("/sources", params={"item": "PL-00231", "kind": "issues"})
    assert resp.status_code == 422


def test_sources_unknown_item_404():
    resp = client.get("/sources", params={"item": "PL-NOPE", "kind": "issues", "depot": "DPO-WAG-01"})
    assert resp.status_code == 404


def test_sources_unknown_kind_422():
    resp = client.get("/sources", params={"item": "PL-00231", "depot": "DPO-WAG-01", "kind": "bogus"})
    assert resp.status_code == 422


def test_outcomes_has_overall_accuracy_and_rows():
    body = client.get("/outcomes").json()
    assert 0 <= body["overall_accuracy_pct"] <= 100
    assert body["rows"]
    golden = next(
        r for r in body["rows"] if r["item"]["pl_number"] == "PL-00231" and r["depot"]["code"] == "DPO-WAG-01"
    )
    assert golden["forecast_p50"] > 0
    assert golden["actual_recent_mean"] > 0
    assert 0 <= golden["wape"] <= 2  # WAPE can exceed 1 for a bad fit, but not wildly for this seed
    # Round 4 R7: backtest_error can hold MASE (unbounded) once a model wins on
    # it — the outcomes endpoint must report the real WAPE for this metric
    # (from candidate_scores), not re-purpose whatever's in backtest_error.
    assert body["overall_accuracy_pct"] > 50, "accuracy should reflect real WAPE, not a mislabeled MASE value"


def test_exceptions_csv_export():
    resp = client.get("/exceptions.csv")
    assert resp.status_code == 200
    assert resp.headers["content-type"].startswith("text/csv")
    lines = resp.text.strip().splitlines()
    assert lines[0] == "pl_number,description,depot,priority,days_left,reason,officer,assignee,status"
    all_exceptions = client.get("/exceptions").json()
    assert len(lines) - 1 == len(all_exceptions)


def test_proposals_csv_export():
    resp = client.get("/proposals.csv")
    assert resp.status_code == 200
    assert resp.headers["content-type"].startswith("text/csv")
    lines = resp.text.strip().splitlines()
    assert lines[0] == "pl_number,depot,type,qty,land_by,source_depot,status"
    all_proposals = client.get("/proposals").json()
    assert len(lines) - 1 == len(all_proposals)


def test_draft_demand_403_when_flag_off():
    proposals = client.get("/proposals").json()
    demand = next(p for p in proposals if p["type"] == "demand")
    resp = client.get(f"/proposals/{demand['id']}/draft-demand")
    assert resp.status_code == 403


def test_draft_demand_csv_when_flag_on_and_approved():
    from sanchay.config import settings

    proposals = client.get("/proposals").json()
    demand = next(p for p in proposals if p["type"] == "demand" and p["status"] == "pending")
    client.post(f"/proposals/{demand['id']}/decision", json={"decision": "approve"})

    settings.demand_proposal_write_enabled = True
    try:
        resp = client.get(f"/proposals/{demand['id']}/draft-demand")
        assert resp.status_code == 200
        assert resp.headers["content-type"].startswith("text/csv")
        lines = resp.text.strip().splitlines()
        assert lines[0] == "pl_number,depot_code,qty,land_by,requested_by,reasons"
        assert demand["item"]["pl_number"] in lines[1]
    finally:
        settings.demand_proposal_write_enabled = False


def test_draft_demand_422_when_not_approved_demand():
    from sanchay.config import settings

    proposals = client.get("/proposals").json()
    pending_demand = next((p for p in proposals if p["type"] == "demand" and p["status"] == "pending"), None)
    assert pending_demand is not None

    settings.demand_proposal_write_enabled = True
    try:
        resp = client.get(f"/proposals/{pending_demand['id']}/draft-demand")
        assert resp.status_code == 422
    finally:
        settings.demand_proposal_write_enabled = False
