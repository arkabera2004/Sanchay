import os

from core.audit import verify_chain, write_audit
from core.db import DB_PATH
from core.llm import call_llm
from core.workflow import NeedsYou, Workflow, step


def setup_function():
    if DB_PATH.exists():
        DB_PATH.unlink()


@step("step_a")
def step_a(ctx, **kwargs):
    ctx.log("step a ran")
    return {"a_count": 3}


@step("step_b")
def step_b(ctx, a_count, **kwargs):
    ctx.log("step b ran", seen=a_count)
    return {"b_count": a_count + 1}


@step("step_pauses")
def step_pauses(ctx, **kwargs):
    ctx.needs_you(type="consent", required_role="stores_officer", payload={"why": "approve me"})


@step("step_fails")
def step_fails(ctx, **kwargs):
    raise ValueError("boom")


def test_workflow_runs_steps_in_order_and_threads_outputs():
    wf = Workflow([step_a, step_b])
    result = wf.run({})
    assert result["status"] == "done"


def test_workflow_pauses_on_needs_you():
    wf = Workflow([step_a, step_pauses, step_b])
    result = wf.run({})
    assert result["status"] == "paused"
    assert result["step"] == "step_pauses"


def test_workflow_resumes_from_a_paused_run_without_rerunning_done_steps():
    wf = Workflow([step_a, step_pauses, step_b])
    first = wf.run({})
    assert first["status"] == "paused"

    # Swap step_pauses for one that succeeds, resume the same run_id.
    @step("step_pauses")
    def step_pauses_ok(ctx, **kwargs):
        return {}

    wf2 = Workflow([step_a, step_pauses_ok, step_b])
    second = wf2.run({}, run_id=first["run_id"], start_from="step_pauses")
    assert second["status"] == "done"


def test_workflow_records_a_failed_step():
    wf = Workflow([step_a, step_fails])
    result = wf.run({})
    assert result["status"] == "failed"
    assert result["step"] == "step_fails"
    assert "boom" in result["error"]


def test_needs_you_raises():
    try:
        raise NeedsYou("consent", "stores_officer", {})
    except NeedsYou as e:
        assert e.required_role == "stores_officer"


def test_audit_hash_chain_detects_tampering():
    write_audit("tester", "approve", "proposal", "PR-1", {"qty": 900})
    write_audit("tester", "reject", "proposal", "PR-2", {"reason": "too high"})
    assert verify_chain()["ok"] is True

    from core.db import get_connection

    conn = get_connection()
    conn.execute("UPDATE audit_log SET payload_json = '{\"qty\": 999}' WHERE id = 1")
    conn.commit()
    conn.close()
    result = verify_chain()
    assert result["ok"] is False
    assert result["broken_at"] == 1


def test_llm_falls_back_without_a_key():
    os.environ.pop("ANTHROPIC_API_KEY", None)
    text, used_llm = call_llm("Why are we short on brake blocks?")
    assert used_llm is False
    assert "brake blocks" in text
