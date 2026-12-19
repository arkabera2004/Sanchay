"""Pydantic response/request models for the /sanchay API (Board 3 ·
API). One model per endpoint shape - built by hand from the dict rows
`store.py`'s plain sqlite3 connection returns, not `from_attributes`,
since there's no ORM layer underneath to read attributes off.
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class RunCreateRequest(BaseModel):
    workspace: str = Field(min_length=1)
    params: dict = Field(default_factory=dict)
    run_cap_usd: float | None = Field(default=None, ge=0)
    auto_approve: bool = False


class RunOut(BaseModel):
    run_id: str
    status: Literal["done", "paused", "failed"]
    step: str | None = None
    error: str | None = None


class SourceFreshness(BaseModel):
    name: str
    last_extract: str | None = None
    rows: int | None = None
    stale: bool = False


class SnapshotOut(BaseModel):
    as_of: str | None
    sources: list[SourceFreshness]
