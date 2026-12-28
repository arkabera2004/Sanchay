# D1: demo_reset.sh / demo_start.sh - real output

## `scripts/demo_reset.sh` (second run, after the has_rows() fix)

```
[PASS] 2,840 item-depot pairs - got 2840
... (every self-check line PASS, seed 73)
[demo_reset] starting the backend on :8020
[demo_reset] starting one full weekly run (no pairs_limit) - timeout 1800s, progress every 60s
[demo_reset] weekly run still in progress - 60s elapsed (run 7375d8de)
[demo_reset] weekly run still in progress - 120s elapsed (run 7375d8de)
[demo_reset] weekly run still in progress - 181s elapsed (run 7375d8de)
[demo_reset] weekly run still in progress - 241s elapsed (run 7375d8de)
[demo_reset] weekly run still in progress - 301s elapsed (run 7375d8de)
[demo_reset] weekly run still in progress - 361s elapsed (run 7375d8de)
[demo_reset] weekly run still in progress - 422s elapsed (run 7375d8de)
[demo_reset] weekly run still in progress - 482s elapsed (run 7375d8de)
[demo_reset] weekly run still in progress - 542s elapsed (run 7375d8de)
[demo_reset] weekly run finished: status=paused, 542s
[demo_reset] refreshing analytics
[demo_reset] check: GET /sanchay/home items_checked == 2840
[demo_reset] ok: items_checked=2840
[demo_reset] check: hero proposal (PL 3010 2217, WD-A) exists and is pending
[demo_reset] ok: hero proposal is pending
[demo_reset] check: every analytics endpoint returns 200 with non-empty tables
[demo_reset] ok: /sanchay/analytics/inventory
[demo_reset] ok: /sanchay/analytics/abc-ved
[demo_reset] ok: /sanchay/analytics/consumption
[demo_reset] ok: /sanchay/analytics/vendors
[demo_reset] ok: /sanchay/analytics/orders
[demo_reset] ok: /sanchay/analytics/impact
[demo_reset] check: GET /audit/verify returns ok
[demo_reset] ok: /audit/verify ok=True
[demo_reset] stopping the backend (demo_start.sh brings it back up cleanly)
[demo_reset] DEMO RESET OK - weekly run took 542s
```

Real weekly-run time on this machine: **542s (~9 min)**, matching
TESTING.md's documented 5-9 min window for the full dataset.

## `scripts/demo_start.sh` (second run, after the BUILD_ID fix)

First run found a real bug: the staleness check only tested
`[ -d .next ]`, and a leftover `next dev` cache (a `.next/dev/` folder
with no `BUILD_ID`) satisfied that test, so the script skipped the
real build and `next start` crashed immediately ("Could not find a
production build in the '.next' directory"). Fixed to check
`.next/BUILD_ID` specifically; frontend route list below is after that fix.

```
[demo_start] checking web/.env.local points at :8020
[demo_start] starting the backend on :8020
[demo_start] waiting for backend health
[demo_start] building the frontend (next build)
✓ Compiled successfully in 5.4s
✓ Generating static pages using 7 workers (20/20) in 278ms
[demo_start] starting the frontend on :3020
[demo_start] waiting for frontend health
[demo_start] pre-warming every page
[demo_start] warmed / -> 200
[demo_start] warmed /exceptions -> 200
[demo_start] warmed /items -> 200
[demo_start] warmed /depots -> 200
[demo_start] warmed /run -> 200
[demo_start] warmed /accuracy -> 200
[demo_start] warmed /policy -> 200
[demo_start] warmed /sources -> 200
[demo_start] warmed /proposals -> 200
[demo_start] warmed /audit -> 200
[demo_start] warmed /analytics/inventory -> 200
[demo_start] warmed /analytics/abc-ved -> 200
[demo_start] warmed /analytics/consumption -> 200
[demo_start] warmed /analytics/vendors -> 200
[demo_start] warmed /analytics/orders -> 200
[demo_start] warmed /analytics/impact -> 200
[demo_start] warmed /proposals/4 -> 200
[demo_start] warmed /items/3010%202217/WD-A -> 200
[demo_start] Sanchay is up:
[demo_start]   frontend  http://127.0.0.1:3020
[demo_start]   backend   http://127.0.0.1:8020  (http://127.0.0.1:8020/docs for the full API)
```

Every page pre-warmed 200. Backend (8020) and frontend (3020) left
running after this for D2 onward.
