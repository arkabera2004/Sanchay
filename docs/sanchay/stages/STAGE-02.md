# Stage 2 — Data generator

## What was built

`data/sanchay/generate.py` + `data/sanchay/genlib/` (entities, demand, fleet,
months, stock, ledger, mess, planted, policy, variants, checks):

- **Entities**: 12 depots, 180 vendors (25 unreliable), 260 items (12
  families, `30xx xxxx` PL numbers), 2,840 item-depot pairs (190-252 per
  depot).
- **Demand**: pattern mix exactly 1,420 Steady / 760 Seasonal / 540 Lumpy /
  120 New; Steady/Seasonal use `level x season x fleet x overhaul x shift`
  with a Poisson/over-dispersed draw; Lumpy uses a Bernoulli issue
  probability x lognormal lot size; New borrows an analog's own series
  scaled 0.8-1.2x; 9% of all pairs get a 12-month level shift.
- **Fleet/overhaul**: `fleet_holdings.csv` + `overhaul_schedule.csv`, 576
  rows each (36 history + 12 planned-ahead months x 12 depots).
- **Stock simulation**: month-by-month opening+receipts-issues=closing under
  an old-style flat-buffer reorder rule (not the new safety-stock formula),
  orders split into 2-3 part-deliveries, lost demand recorded to
  `groundtruth_events.csv` when stock can't cover a month's issues.
- **Daily ledgers**: `imms_issues.csv` (monthly totals split into daily
  notes weighted toward early weekdays) and a 12-month-only `udm_ledger.csv`
  (issue/return/transfer_in/transfer_out).
- **Extract mess**: ~0.6% duplicate rows, ~0.4% negative corrections, ~1%
  missing-unit rows, 2% late postings.
- **Planted cases**: the hero (PL 3010 2217, Composition brake block @ WD-A,
  safety item, Rs 402, AAC on record 14,400, 820 on hand, open PO 4,000 from
  Vendor 1042 promised 18 Dec due 12 Jan, issues up 22% in the last six
  weeks, a 140-day surplus at WD-D) plus 9 other named items and 2 more
  donor pairs, injected by relabeling existing items/pairs in place (never
  deleting one, so nothing else is orphaned).
- **policy.json**, three connector-failure variants, hard self-checks +
  `SUMMARY.md`.

## Proof numbers

```
depots=12 vendors=180 items=260 item_depot pairs=2840
fleet_holdings=576 overhaul_schedule=576
ireps_orders=10010 imms_receipts=21154 (spec: ~9,410 / ~21,000)
groundtruth_events=2705, 2.65% of pair-months (spec: ~4%)
imms_issues=1259195 (spec: ~1.2M) udm_ledger=656332 (spec: ~640,000)
```

All 10 self-checks PASS on every run, including the hero's exact numbers.
Generator runtime: **~6 seconds** (budget: < 2 minutes).

`pytest tests/sanchay -q` → **34 passed** (determinism, entity counts, stock
invariants, ledger/mess bands, 8 planted-case tests, variants, runtime,
SUMMARY.md content).

`ruff check .` → All checks passed.

## Commits

13 commits on `sanchay/stage-02` (branched from `sanchay/integration`):
entities, demand engine, stock simulation, ledger, root README (user
request, mid-stage), planted cases + policy.json, extract mess, variants +
self-checks, this stage's docs.

## Deviations from the literal spec (all logged in DECISIONS.md)

- Several counts (orders, receipts, issues, ledger, stockout share) are
  genuinely stochastic-simulation outputs, calibrated by iterating
  parameters against the real output rather than derived from one formula
  — landed within a few percent of each target, not exact.
- A handful (≤5 of 2,840) of pairs can drift pattern category when planting
  named cases, since an item's own pairs aren't guaranteed to include one
  of every pattern to swap from.
- "Exactly 14 exceptions" can't be checked yet — that's Stage 5's policy
  logic acting on this raw data, not something Stage 2 can verify alone.
- Variants are lightweight `extract_status.json` metadata, not three full
  duplicate datasets (Stage 3's connector only needs freshness/presence,
  not the full transactional rows).
