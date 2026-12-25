# Fresh clone test (V7)

Cloned `sanchay/analytics-ui` fresh into `/tmp/sanchay-fresh` and followed
the README's documented setup exactly, on ports 8030 (backend) / 3030
(frontend) instead of the usual 8010/3010:

```
python3.12 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
pip install -e accelerators/sanchay
python data/sanchay/generate.py          # all self-checks passed
uvicorn api.main:app --port 8030
curl -X POST ".../sanchay/runs?sync=true" ... (as_of 2026-12-07, no pairs_limit)
cd web && npm install && npm run dev -- --port 3030
```

(`web/.env.local` set to `NEXT_PUBLIC_SANCHAY_API_BASE=http://127.0.0.1:8030`
— not yet documented in the README; see V8.)

## Result

- `generate.py`: all self-checks pass (same as always - deterministic,
  seed 73).
- Weekly run: `status: "paused"` at `step: "recoupment_planner"` - this is
  the correct, designed terminal state (a weekly run drafts a proposal
  per exception and pauses for a stores officer to review - see
  `test_recoupment_planner_drafts_a_proposal_per_exception_and_pauses`),
  not a failure.
- Analytics rollup ran automatically after the run (no manual trigger
  needed): `inventory.stock_value` = `63339507769.105`, matching V1's
  cross-checked figure exactly.
- All 6 analytics pages opened in a real browser (Playwright) against the
  fresh servers, with real numbers and zero console/network errors:

| Page | First stat card |
|---|---|
| Inventory health | Stock value: Rs 432.1 crore |
| ABC-VED analysis | A items: 38 / Rs 7986.8 crore |
| Consumption trends | Issues (12 months): Rs 961.4 crore |
| Vendor performance | Delivered within 15 days of promise: 82% |
| Orders and dues | Open orders: 81 / Rs 200.1 crore |
| Decisions and impact | "No decisions match these filters" |

Impact's empty state is correct, not a bug: a freshly-generated run has no
decided proposals yet (decisions are a human stores-officer action taken
after the run pauses) - this is exactly the empty state F9/Q3 built and
verified, now confirmed on genuinely fresh data with zero prior manual
decisions, rather than the long-lived dev DB used for every other check
in this verification pass.

## Gap found (environmental, not app code)

Ran out of disk space mid-way through this check (`npm install` failed
with `ENOSPC`) - root cause: an unrelated project's old Claude session
temp directory (2.7GB) under `/private/tmp/claude-501/`, not this
project. Removed with the user's explicit go-ahead, which recovered
enough space to finish. Not a Sanchay issue; noted here only because it
blocked this check.
