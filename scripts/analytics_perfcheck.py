"""V5 - performance check: every analytics GET endpoint's p95 latency
must be under 300ms (rollup tables are pre-computed so a GET should
just be a read, never recompute inline - see DESIGN.md).
"""
from __future__ import annotations

import json
import sys
import time
import urllib.request

API = "http://127.0.0.1:8020"
ADMIN = {"X-Role": "controlling_officer"}
PAGES = ["inventory", "abc-ved", "consumption", "vendors", "orders", "impact"]
N = 100


def timed_get(path: str) -> float:
    req = urllib.request.Request(f"{API}{path}", headers=ADMIN)
    start = time.perf_counter()
    with urllib.request.urlopen(req) as res:
        res.read()
    return (time.perf_counter() - start) * 1000


def p95(values: list[float]) -> float:
    s = sorted(values)
    idx = int(round(0.95 * (len(s) - 1)))
    return s[idx]


def main() -> None:
    failures = []
    report_lines = ["# Analytics performance check (V5)", "", "| Page | p50 (ms) | p95 (ms) | max (ms) |", "|---|---|---|---|"]
    for page in PAGES:
        samples = [timed_get(f"/sanchay/analytics/{page}") for _ in range(N)]
        p50 = sorted(samples)[len(samples) // 2]
        p95v = p95(samples)
        report_lines.append(f"| {page} | {p50:.1f} | {p95v:.1f} | {max(samples):.1f} |")
        print(f"{page}: p50={p50:.1f}ms p95={p95v:.1f}ms max={max(samples):.1f}ms")
        if p95v >= 300:
            failures.append(f"{page}: p95={p95v:.1f}ms >= 300ms")

    from pathlib import Path
    out_path = Path(__file__).parent.parent / "docs" / "sanchay" / "analytics" / "PERFCHECK.md"
    out_path.write_text("\n".join(report_lines) + "\n")
    print(f"\nWrote {out_path}")

    if failures:
        print("\nFAILURES:", file=sys.stderr)
        for f in failures:
            print(f" - {f}", file=sys.stderr)
        sys.exit(1)
    print("\nAll endpoints under 300ms p95.")


if __name__ == "__main__":
    main()
