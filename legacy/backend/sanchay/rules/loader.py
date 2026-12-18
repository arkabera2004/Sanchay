"""Loads backend/sanchay/rules/rulebook.toml — the single source of truth
for every policy constant. No value is hardcoded in agent code; everything
traces back to a rule with an honest status (official/assumed/to_verify).
"""

from __future__ import annotations

import tomllib
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any

RULEBOOK_PATH = Path(__file__).parent / "rulebook.toml"


@dataclass(frozen=True)
class Rule:
    id: str
    value: Any
    unit: str
    description: str
    status: str  # official | assumed | to_verify
    source_title: str
    source_url: str
    source_section: str


@lru_cache(maxsize=1)
def load_rules() -> dict[str, Rule]:
    with RULEBOOK_PATH.open("rb") as f:
        data = tomllib.load(f)
    return {r["id"]: Rule(**r) for r in data["rule"]}


def get_rule(rule_id: str) -> Rule:
    rules = load_rules()
    if rule_id not in rules:
        raise KeyError(f"no rule with id '{rule_id}' in rulebook.toml")
    return rules[rule_id]
