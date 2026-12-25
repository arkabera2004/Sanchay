"""V4 - rights check: a stores_officer with an X-Depot header must see
only their own depot's analytics, regardless of any depot= they pass,
and must match what an unrestricted role sees when explicitly scoped
to that same depot (per _effective_depot in api.py).
"""
from __future__ import annotations

import json
import sys
import urllib.request

API = "http://127.0.0.1:8020"
OFFICER = {"X-Role": "stores_officer", "X-Depot": "WD-D"}
ADMIN = {"X-Role": "controlling_officer"}
PAGES = ["inventory", "abc-ved", "consumption", "vendors", "orders", "impact"]


def api_get(path: str, headers: dict) -> dict:
    req = urllib.request.Request(f"{API}{path}", headers=headers)
    with urllib.request.urlopen(req) as res:
        return json.loads(res.read())


def main() -> None:
    failures = []
    for page in PAGES:
        own = api_get(f"/sanchay/analytics/{page}", OFFICER)
        spoof = api_get(f"/sanchay/analytics/{page}?depot=WD-A", OFFICER)
        admin_at_wdd = api_get(f"/sanchay/analytics/{page}?depot=WD-D", ADMIN)

        pinned = own == spoof
        matches_admin = own == admin_at_wdd
        print(f"{page}: pinned={pinned} matches_admin_at_WD-D={matches_admin}")
        if not pinned:
            failures.append(f"{page}: stores_officer depot=WD-A spoof returned different data than their own depot")
        if not matches_admin:
            failures.append(f"{page}: stores_officer@WD-D != controlling_officer?depot=WD-D")

    if failures:
        print("\nFAILURES:", file=sys.stderr)
        for f in failures:
            print(f" - {f}", file=sys.stderr)
        sys.exit(1)
    print("\nAll pages: stores_officer is correctly pinned to their own depot.")


if __name__ == "__main__":
    main()
