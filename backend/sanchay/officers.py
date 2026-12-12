"""Demo officer identity — no real auth. See docs/DECISIONS.md, Round 3 C2."""

from __future__ import annotations

DEFAULT_OFFICER = "Stores Officer"

# Same roster api/main.py's _officer_for() already assigns by depot zone.
OFFICERS = ["R. Sharma", "A. Patil", "S. Banerjee", "K. Singh", "M. Reddy"]


def resolve_officer(header_value: str | None) -> str:
    if header_value and header_value in OFFICERS:
        return header_value
    return DEFAULT_OFFICER
