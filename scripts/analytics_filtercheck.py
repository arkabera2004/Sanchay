"""V2 - for each analytics page: apply each shared filter alone and then
all together, confirm the numbers actually change, and confirm
depot-filtered totals across all 12 depots add back up to the unfiltered
total (for the pages where a depot-level total is meaningful - A2's ABC/
VED classification is item-level, shared across depots, so a per-depot
sum would double-count items and isn't checked here).
"""

from __future__ import annotations

import json
import sys
import urllib.parse
import urllib.request
from pathlib import Path

API = "http://127.0.0.1:8020"
ADMIN = {"X-Role": "controlling_officer"}  # unrestricted, so depot= actually filters rather than being overridden
DEPOTS = [f"WD-{c}" for c in "ABCDEFGHIJKL"]
FAMILY = "Brake gear"
CRITICALITY = "vital"


def api_get(path: str, params: dict) -> dict:
    qs = urllib.parse.urlencode({k: v for k, v in params.items() if v is not None})
    req = urllib.request.Request(f"{API}{path}?{qs}", headers=ADMIN)
    with urllib.request.urlopen(req) as res:
        return json.loads(res.read())


def get_path(d: dict, path: str):
    cur = d
    for part in path.split("."):
        cur = cur[part]
    return cur


def close_enough(a: float, b: float, tol: float = 0.005) -> bool:
    denom = max(abs(a), abs(b), 1e-9)
    return abs(a - b) / denom <= tol


PAGES = [
    ("inventory", "stock_value", True),
    ("abc-ved", "stat_cards.a_items.value", False),
    ("consumption", "issues_value_12mo", True),
    ("vendors", "scorecard.total", False),  # vendor count isn't depot-additive either (a vendor can supply several depots)
    ("orders", "open_orders.value", True),
    ("impact", "decided_count", True),
]


def main() -> None:
    failures = []
    report_lines = ["# Analytics filter check (V2)", ""]

    for page, field, check_depot_sum in PAGES:
        base = api_get(f"/sanchay/analytics/{page}", {})
        base_val = get_path(base, field)

        depot_val = get_path(api_get(f"/sanchay/analytics/{page}", {"depot": "WD-A"}), field)
        family_val = get_path(api_get(f"/sanchay/analytics/{page}", {"family": FAMILY}), field)
        crit_val = get_path(api_get(f"/sanchay/analytics/{page}", {"criticality": CRITICALITY}), field)
        combo_val = get_path(api_get(f"/sanchay/analytics/{page}", {"depot": "WD-A", "family": FAMILY, "criticality": CRITICALITY}), field)

        for label, val in [("depot=WD-A", depot_val), ("family", family_val), ("criticality", crit_val), ("all three", combo_val)]:
            changed = not close_enough(base_val, val) if base_val else val != base_val
            report_lines.append(f"- {page}.{field}: unfiltered={base_val} vs {label}={val} -> {'changed' if changed else 'UNCHANGED'}")
            if not changed and base_val != 0:
                failures.append(f"{page}.{field} did not change under {label} filter ({base_val} -> {val})")

        if check_depot_sum:
            per_depot_sum = sum(get_path(api_get(f"/sanchay/analytics/{page}", {"depot": d}), field) for d in DEPOTS)
            ok = close_enough(per_depot_sum, base_val)
            report_lines.append(f"- {page}.{field}: sum across all 12 depots = {per_depot_sum:.6g} vs unfiltered = {base_val:.6g} -> {'OK' if ok else 'MISMATCH'}")
            if not ok:
                failures.append(f"{page}.{field} per-depot sum {per_depot_sum} != unfiltered {base_val}")

    out_path = Path(__file__).parent.parent / "docs" / "sanchay" / "analytics" / "FILTERCHECK.md"
    out_path.write_text("\n".join(report_lines) + "\n")
    print("\n".join(report_lines))
    print(f"\nWrote {out_path}")

    if failures:
        print("\nFAILURES:", file=sys.stderr)
        for f in failures:
            print(f" - {f}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
