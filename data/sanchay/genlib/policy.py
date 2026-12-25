"""policy.json — service levels, coverage caps, lead-time source, rounding.

Every rule carries a `source`: `"assumed"` (no public instruction cited) or
`"to_verify"` (a named instruction appears in the handoff, but no URL was
given and none was opened/confirmed in this build — never marked
`"official"` without an actually-opened, actually-checked source).
Board 5 S2.17 / Board 6 open point 4.
"""

from __future__ import annotations

POLICY = {
    "service_level_by_criticality": {
        "safety": {"value": 0.99, "source": "assumed"},
        "vital": {"value": 0.97, "source": "assumed"},
        "essential": {"value": 0.95, "source": "assumed"},
        "desirable": {"value": 0.90, "source": "assumed"},
    },
    "max_cover_days_by_criticality": {
        "safety": {"value": 180, "source": "to_verify", "cited_as": "SECR, Recoupment of Stock items"},
        "vital": {"value": 150, "source": "to_verify", "cited_as": "SECR, Recoupment of Stock items"},
        "essential": {"value": 120, "source": "to_verify", "cited_as": "SECR, Recoupment of Stock items"},
        "desirable": {"value": 90, "source": "to_verify", "cited_as": "SECR, Recoupment of Stock items"},
    },
    "review_period_by_criticality": {
        "safety": {"value": "weekly", "source": "assumed"},
        "vital": {"value": "weekly", "source": "assumed"},
        "essential": {"value": "every two weeks", "source": "assumed"},
        "desirable": {"value": "monthly", "source": "assumed"},
    },
    "lead_time_source": {"value": "purti", "fallback": "purchase_order", "source": "assumed"},
    "forecast_horizon_months": {"value": 12, "source": "assumed"},
    "round_order_qty_to": {"value": "pack_size", "source": "assumed"},
    "smallest_change_worth_raising_pct_of_aac": {"value": 0.10, "source": "assumed"},
    "aac_baseline": {
        "value": "average of the last 1-3 fiscal years' consumption",
        "source": "to_verify", "cited_as": "SECR, Recoupment of Stock items",
    },
    "aac_review_annual": {"value": True, "source": "to_verify", "cited_as": "ECR Stores Instruction No. 132"},
    "analytics_thresholds": {
        "non_moving_months": {"value": 12, "source": "assumed"},
        "slow_moving_max_months_with_issues": {"value": 3, "source": "assumed"},
        "abc_split": {"value": [0.7, 0.9], "source": "assumed"},
        "mover_change_pct": {"value": 0.2, "source": "assumed"},
        "vendor_band_avg_delay_days": {"value": [10, 15], "source": "assumed"},
        "vendor_on_time_window_days": {"value": 15, "source": "assumed"},
    },
}


def write_policy_json(out_path) -> None:
    import json

    out_path.write_text(json.dumps(POLICY, indent=2))
