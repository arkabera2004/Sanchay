"""Purti stub: real lead times per vendor/item, standing in for the sibling module."""

from __future__ import annotations

import statistics
from dataclasses import dataclass

from sqlalchemy.orm import Session

from sanchay.models import LeadTimeObservation


@dataclass
class LeadTimeStats:
    mean_days: float
    std_days: float
    observations: int


def lead_time_stats(session: Session, vendor_id: int, item_id: int) -> LeadTimeStats:
    obs = (
        session.query(LeadTimeObservation)
        .filter_by(vendor_id=vendor_id, item_id=item_id)
        .all()
    )
    days = [(o.received - o.ordered).days for o in obs]
    if not days:
        return LeadTimeStats(mean_days=45.0, std_days=5.0, observations=0)
    mean = statistics.fmean(days)
    std = statistics.pstdev(days) if len(days) > 1 else 5.0
    return LeadTimeStats(mean_days=mean, std_days=max(std, 1.0), observations=len(days))
