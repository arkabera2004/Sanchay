"""ctx.llm — phrases a figures dict through a short prompt. Calls Anthropic's
Messages API directly over stdlib urllib (no SDK — Section 0.5 allows only
lightgbm/shap as new dependencies). Falls back to a plain, deterministic
template when ANTHROPIC_API_KEY is unset or the call fails for any reason,
so the product always works without a key."""

import json
import os
import urllib.request

ANTHROPIC_URL = "https://api.anthropic.com/v1/messages"
MODEL = "claude-sonnet-5"


def call_llm(prompt: str, max_tokens: int = 400) -> tuple[str, bool]:
    """Returns (text, used_llm). used_llm is False whenever the template
    fallback was used, so callers can log the distinction."""
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        return _template_fallback(prompt), False
    try:
        body = json.dumps({
            "model": MODEL,
            "max_tokens": max_tokens,
            "messages": [{"role": "user", "content": prompt}],
        }).encode()
        req = urllib.request.Request(
            ANTHROPIC_URL, data=body, method="POST",
            headers={
                "x-api-key": api_key,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json",
            },
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read())
        text = "".join(block.get("text", "") for block in data.get("content", []))
        return (text or _template_fallback(prompt)), bool(text)
    except Exception:  # noqa: BLE001 — any failure must fall back, never raise
        return _template_fallback(prompt), False


def _template_fallback(prompt: str) -> str:
    """A plain, deterministic answer built from the prompt's own content —
    never an error message, since the product must work without a key."""
    first_line = prompt.strip().splitlines()[0] if prompt.strip() else ""
    return f"Here is what the records show: {first_line}".strip()
