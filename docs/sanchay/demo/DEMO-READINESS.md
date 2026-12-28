# D10: demo readiness

Status as of 2026-12-28, branch `sanchay/demo-ready` (merged into
`sanchay/stage-09-ui` via PR #50, `sanchay/stage-09-ui -> main` opened for
review as PR #51 but **not merged**), tag `demo-ready-20261228`.

## GO/NO-GO

| Area | Status | Evidence |
|---|---|---|
| D1 reset/start/stop scripts | **GO** | `scripts/demo_reset.sh`, `demo_start.sh`, `demo_stop.sh`; tag `checkpoint/demo-d1`; final run this session: 300s, "DEMO RESET OK" |
| D2 API smoke | **GO** | `docs/sanchay/demo/API-SMOKE.md` - 36/36 ok; tag `checkpoint/demo-d2` |
| D3 button audit | **GO** | `docs/sanchay/demo/BUTTON-AUDIT.md` - 1,382 controls, 2 FAILs, both explained in `docs/sanchay/DECISIONS.md` (neither a dead control); tag `checkpoint/demo-d3` |
| D4 e2e suite | **GO** | 67 passed, 2 skipped (exhausted test-proposal pool, expected), 0 failed; tag `checkpoint/demo-d4` |
| D5 demo script | **GO** | `docs/sanchay/demo/DEMO-SCRIPT.md` - real numbers read live from the API, with sanity checks and an honest accuracy story |
| D6 text-scan | **GO, with a caveat** | `docs/sanchay/demo/TEXT-SCAN.md` - 18 of 31 routes, 1440x900 only, 0 failing. The other 13 state-fixture routes and the 1366x768/1920x1080 resolutions were not scanned this pass - see Known limitations |
| D7 accessibility | **GO** | AppShell's scrolling `<main>` given keyboard focus; 16/16 axe checks clean (no serious/critical violations) |
| D8 performance | **GO** | `docs/sanchay/demo/PERF.md` - pages <1s pre-warmed, API p95 167ms (target 300ms), weekly run 300-360s (target 10min) |
| D9 full test suite | **GO** | `docs/sanchay/TESTING.md` - ruff/pytest(367 passed)/tsc/eslint/build/e2e all green; a real fresh-clone smoke test confirmed real numbers on a from-scratch checkout; tag `checkpoint/demo-d9` |

## Known limitations (tell the client)

- **Weekly run has no literal Pause/Resume UI.** It has live polling while
  running, a natural pause when a step needs officer consent, and a real
  Retry-from-failed-step button - but no user-togglable pause/resume toggle.
  This matches the already-logged `/runs/{id}/resume` gap in
  `docs/sanchay/CONTRACT-GAPS.md`.
- **Home's figures don't re-scope by viewer role.** Switching between Stores
  and Controlling officer changes every Analytics page's figures, but
  `GET /sanchay/home` has no identity/depot parameter at all, so Home always
  shows the same global numbers regardless of who's viewing. Logged in
  `docs/sanchay/DECISIONS.md`; not changed this pass since it's a product
  decision about which Home figures (if any) should narrow per officer.
- **D6's text-scan covered 18 of 31 routes at one resolution.** The 13
  design-state fixtures (`?state=s01`-`s13`) and the 1366x768/1920x1080
  resolutions weren't scanned this pass - time-boxed in favor of the 18
  routes a real officer actually uses day to day.
- **D9's fresh-clone check ran sequentially, not concurrently, on
  8020/3020.** `demo_reset.sh`/`demo_start.sh` hardcode those ports (no env
  override), so verifying a true from-scratch checkout meant stopping the
  main checkout's servers first, running the clone's own reset/start on the
  same ports, confirming real numbers, then restarting the main checkout -
  not a side-by-side 8030/3030 run.
- **Two D3 button-audit FAILs, both explained, neither a dead control**: a
  proposal that a lower-index control in the same audit route had already
  decided (so a later index's pending-only field legitimately disappeared on
  reload), and a frozen `?state=s05` design fixture whose "Run extract now"
  button calls the real backend action but the fixture never reflects it
  (same known limitation as `?state=s13`).

## Housekeeping

- Commits merged into `sanchay/stage-09-ui` via PR #50: 49.
- `checkpoint/*` tags: `checkpoint/demo-d1`, `checkpoint/demo-d2`,
  `checkpoint/demo-d3`, `checkpoint/demo-d4`, `checkpoint/demo-d9`.
- `demo-ready-20261228` tags the merged `sanchay/stage-09-ui` HEAD.
- `git status` clean on `sanchay/demo-ready`; everything pushed.

## Running

- Backend: `http://127.0.0.1:8020` (docs at `/docs`)
- Frontend: `http://127.0.0.1:3020`
