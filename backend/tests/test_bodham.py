from unittest.mock import MagicMock, patch

from sanchay.bodham import answer
from sanchay.config import settings
from sanchay.db import get_session
from sanchay.orchestrator import run_weekly
from sanchay.seed import seed


def setup_module():
    seed()
    run_weekly()


def test_answer_unknown_item_is_graceful_not_a_crash():
    db = get_session()
    result = answer(db, "What's up with PL-99999-NOPE?")
    assert result.record_refs == []
    assert "couldn't match" in result.answer.lower()


def test_answer_known_item_refs_include_frontend_route():
    db = get_session()
    result = answer(db, "What's going on with PL-00231?")
    assert result.record_refs
    item_ref = next(r for r in result.record_refs if r["type"] == "item")
    assert item_ref["route"] == "/items/PL-00231/DPO-WAG-01"
    for ref in result.record_refs:
        if ref["type"] in ("exception", "proposal", "forecast"):
            assert ref["route"].startswith("/items/PL-00231/")


def test_answer_uses_llm_when_key_set_and_client_available():
    fake_block = MagicMock(text="Mocked LLM answer about PL-00231.")
    fake_message = MagicMock(content=[fake_block])
    fake_client = MagicMock()
    fake_client.messages.create.return_value = fake_message
    fake_anthropic_module = MagicMock()
    fake_anthropic_module.Anthropic.return_value = fake_client

    original_key = settings.anthropic_api_key
    settings.anthropic_api_key = "test-key"
    try:
        with patch.dict("sys.modules", {"anthropic": fake_anthropic_module}):
            db = get_session()
            result = answer(db, "What's going on with PL-00231?")
        assert result.answer == "Mocked LLM answer about PL-00231."
        assert result.record_refs  # refs still come from the template, not the LLM
        fake_client.messages.create.assert_called_once()
    finally:
        settings.anthropic_api_key = original_key


def test_answer_falls_back_to_template_when_llm_call_fails():
    fake_anthropic_module = MagicMock()
    fake_anthropic_module.Anthropic.side_effect = RuntimeError("network down")

    original_key = settings.anthropic_api_key
    settings.anthropic_api_key = "test-key"
    try:
        with patch.dict("sys.modules", {"anthropic": fake_anthropic_module}):
            db = get_session()
            result = answer(db, "What's going on with PL-00231?")
        assert "PL-00231" in result.answer
        assert result.record_refs
    finally:
        settings.anthropic_api_key = original_key
