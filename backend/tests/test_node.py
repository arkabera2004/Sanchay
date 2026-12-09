import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

import sanchay.node as node_module
from sanchay.db import Base
from sanchay.models import AgentRun, NodeRun


@pytest.fixture
def isolated_session_factory(monkeypatch):
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine)
    monkeypatch.setattr(node_module, "get_session", factory)
    return factory


def test_node_decorator_logs_success(isolated_session_factory):
    @node_module.node("Agent 01", "Weekly trigger")
    def step():
        node_module.record(rows_in=10, rows_out=10, notes="ok")
        return "done"

    token = node_module.current_run_id.set("test-run-1")
    try:
        assert step() == "done"
    finally:
        node_module.current_run_id.reset(token)

    session = isolated_session_factory()
    run = session.query(NodeRun).filter_by(run_id="test-run-1").one()
    assert run.status == "success"
    assert run.rows_in == 10
    assert run.rows_out == 10
    assert run.agent == "Agent 01"


def test_agent_run_context_manager(isolated_session_factory):
    token = node_module.current_run_id.set("test-run-2")
    try:
        with node_module.agent_run("Agent 02", "weekly"):
            pass
    finally:
        node_module.current_run_id.reset(token)

    session = isolated_session_factory()
    run = session.query(AgentRun).filter_by(run_id="test-run-2").one()
    assert run.status == "success"
    assert run.agent == "Agent 02"
