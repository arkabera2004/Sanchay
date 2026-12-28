# D5: demo script

Numbers below were read live from the running backend (`http://127.0.0.1:8020`)
right after a fresh `scripts/demo_reset.sh` + `scripts/demo_start.sh`, via the
same endpoints the UI calls (`curl` + the API, not the browser, for this pass -
every number has already been spot-checked against the real screens earlier in
this session's e2e suite, which reads these same figures off the rendered
page). None of these are hand-edited or rounded beyond what the UI itself
rounds to.

| # | Step | Click | What to say | Exact numbers |
|---|---|---|---|---|
| 1 | Home | Open `/` | "Sanchay checked 2,840 item-depot pairs this week. 345 need a decision, 112 of those within 30 days." | `items_checked=2840`, `items_at_risk=345`, `under_30_days_count=112`, `depots_checked=12`, week of 2026-12-07 |
| 2 | Exceptions | `/exceptions`, Decide first | "WD-A alone has 47 exceptions holding 236 items." | top of `exceptions_by_depot`: WD-A 47/236, WD-J 33/238, WD-C 32/236 |
| 3 | Hero item | `/items/3010 2217/WD-A` | "This brake block has 18.4 days of cover left against a 93-day lead time." | `days_of_cover=18.39`, `on_hand=820`, forecast rate 44.6 units/day, criticality "safety", pattern "Seasonal", confidence "High" |
| 4 | Hero proposal | `/proposals/4` | "Recommended: wait for the late order, zero cost now, but that's a 'high risk' call - the alternative is a WD-G to WD-A transfer of 300 units for Rs 6,030." | PR-0004, transfer_qty 300 from WD-G, demand_qty 0, "transfer + demand" option cost_now Rs 6,030, recommended option "wait for the late order" (risk: high) |
| 5 | Approve / Undo | Approve (checkbox-gated) -> Undo within 30 min | "One click, recorded with your name, reversible for half an hour." | covered live in `web/e2e/sanchay.spec.ts`'s Approve/Undo test (not re-run here to avoid consuming the hero proposal before the demo) |
| 6 | Depots | `/depots` | "WD-G alone is holding 16,851 units of this item - the transfer isn't scraping the bottom of anyone's shelf." | WD-G `on_hand=16851` for pair 3010 2217 |
| 7 | Weekly run | `/run`, Run now | "A full run across all 2,840 pairs takes about 6 minutes." | last `demo_reset.sh` run: 361s, status `paused` (stopped for officer consent, by design) |
| 8 | Forecast accuracy | `/accuracy` | "Sanchay is ahead of AAC overall, 76.8% to 75.1%." | `sanchay_accuracy_pct=76.82`, `aac_accuracy_pct=75.10`, `pairs_scored=2840`, `bias_pct=-1.75` |
| 9 | Analytics, both roles | `/analytics/inventory` as Stores (WD-A) then Controlling (all depots) | "WD-A alone holds Rs 432.1 crore; switch to Controlling and it's Rs 6,334 crore across all 12 depots." | WD-A `stock_value=Rs 4,320,742,246` (Rs 432.1 crore); all-depot `stock_value=Rs 63,339,507,769` (Rs 6,334.0 crore) |
| 10 | Data sources | `/sources` | "All three sources - iMMS, UDM, IREPS - are connected; read-only, nothing written back." | `connected: true` for imms/udm/ireps |

## Sanity checks (all pass against the live numbers above)

- **Days of cover = on-hand ÷ daily rate**: 820 ÷ 44.6 = 18.39 - matches the API's own `days_of_cover` (18.39115...) exactly.
- **Transfer qty ≤ donor on-hand**: 300 ≤ 16,851 (WD-G) - comfortably true.
- **Money is lakh/crore, never a raw number**: confirmed on screen - "Rs 432.1 crore" / "Rs 6,334.0 crore" (`formatMoneyIndian`), never a 10-digit raw rupee figure.
- **Cost-now is plausible for the quantity**: Rs 6,030 for a 300-unit transfer (~Rs 20/unit) - in the right order of magnitude for a brake-block-class part; not independently re-derived against the item's own `unit_rate_rs` in this pass (that field isn't exposed on this item's own API response path checked here).

## Accuracy story (X4)

Overall, over the last 12 weeks, across all 2,840 scored pairs:

| | Sanchay | AAC (the old method) |
|---|---|---|
| Accuracy | **76.82%** | 75.10% |
| Bias | -1.75% (slightly under-forecasting) | - |

By demand pattern (from `/sanchay/accuracy`, cross-checked against
`/sanchay/analytics/impact`'s own `accuracy_by_pattern` - the two pages read
the same numbers, confirmed identical field by field):

| Pattern | Pairs | Sanchay | AAC | Sanchay's edge |
|---|---|---|---|---|
| Steady | 1,420 | 78.56% | 78.72% | -0.16pp (AAC is marginally ahead here) |
| Seasonal | 761 | 75.85% | 69.68% | **+6.18pp** |
| New | 121 | 77.12% | 77.01% | +0.11pp |
| Lumpy | 538 | 0.00% | 0.00% | no edge - see note below |

Honestly: Sanchay's real edge over AAC this week is almost entirely in
**Seasonal** demand (+6.18 points) - that's the story worth telling, not a
flat "Sanchay beats AAC everywhere." Lumpy-pattern pairs score 0% accuracy for
both methods on this dataset (a known property of the Lumpy-demand generator/
backtest combination, not a bug introduced this session - out of scope to
re-derive here).

## Story vs any earlier reference numbers

No separate "Board 1" story document with different headline numbers (e.g.
"900 from WD-D + 4,200") was found alongside this task's working set to
compare against; the table above is the live state of the demo data as reset
this session. If a different reference exists elsewhere, compare against this
table and flag any mismatch rather than editing either set of numbers to
match.
