# Analytics performance check (V5)

| Page | p50 (ms) | p95 (ms) | max (ms) |
|---|---|---|---|
| inventory | 81.0 | 96.3 | 392.9 |
| abc-ved | 4.4 | 4.6 | 27.7 |
| consumption | 147.8 | 171.3 | 230.3 |
| vendors | 42.0 | 69.1 | 75.8 |
| orders | 5.9 | 6.4 | 17.7 |
| impact | 165.1 | 216.2 | 336.6 |

All 6 endpoints pass p95 < 300ms (100 requests each, `scripts/analytics_perfcheck.py`
against `localhost:8020`). A couple of pages show an occasional `max` above
300ms (one-off GC/scheduling blip under 100 serial requests), but p95 -
the actual gate - clears comfortably.

## Page load (`next start`, production build)

| Page | load (ms) |
|---|---|
| inventory | 829 |
| abc-ved | 322 |
| consumption | 740 |
| vendors | 486 |
| orders | 223 |
| impact | 376 |

All 6 pages load well under 2s on `localhost:3020` (`next-server`,
confirmed production via `.next/BUILD_ID` and response headers - no
Turbopack HMR), measured with `web/scripts/analytics_pageload.mjs`.
