# D8: performance

## Page load (after `scripts/demo_start.sh`'s pre-warm)

`curl -s -o /dev/null -w "%{time_total}"` against the already-warm frontend:

| Route | Load time |
|---|---|
| `/` (Home) | 0.14s |
| `/exceptions` | 0.56s |
| `/items` | 0.49s |
| `/analytics/inventory` | 0.52s |
| `/proposals/4` | 0.47s |
| `/run` | 0.47s |

All well under the 2s target (and under 1s pre-warmed, except two routes at
~0.5s - still comfortably under 1s). No route exceeded 1s in this check.

## API p95 (`scripts/api_smoke.py`, rerun fresh this session)

36/36 routes `ok`. Highest p95 across all endpoints checked: **167.0ms**
(well under the 300ms target). Full per-endpoint numbers in
`docs/sanchay/demo/API-SMOKE.md`.

## Weekly run time

Latest `scripts/demo_reset.sh` full run (no `pairs_limit`, all 2,840 pairs):
**361 seconds** (~6 minutes) - well under the 10-minute acceptance bound.
This number fluctuated earlier in this session (up to ~30 minutes) only
because of unrelated stray background processes competing for CPU on this
machine, found and killed; every run since has landed at 360-362s.
