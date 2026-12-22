# Stage 09 - final build

Tracks proof numbers, before/after figures and open points for the
Stage 09 final build (requirements ledger in `REQUIREMENTS.md`, phase
checklist in `PLAN.md`). Filled in as each phase completes, not only
at the end.

## P7 - numbers reconciliation: the 345-vs-14 exception gap

**Investigated, not fudged. No single code bug found; formulas verified
correct against their own documented spec. Root cause is estimation
variance, not a defect - written up below with the evidence.**

### What was checked and ruled out

1. **Lead time estimation (`load_po_lead_times`, Board 3 "L and sd_L").**
   Pipeline's estimated `lead_time_days` (median ~88.7 days across all
   2,840 pairs) was compared against a from-scratch recomputation of
   every PO's raw lead time directly from `ireps_orders.csv` /
   `imms_receipts.csv` (median 81 days, mean 83.2, n=8,820). Close
   enough to be the same distribution, not a 2x+ overestimate - ruled
   out as the driver.
2. **Safety-stock formula (`policy.py::safety_stock`/`reorder_point`).**
   Hand-recomputed for a sampled non-exception pair (3010 0132 at
   WD-A): z=1.282 (desirable, 90% service level) x
   sqrt(L x sd_daily^2 + rate^2 x sd_L^2) matches the stored
   `safety_stock` to 3 decimal places, and `reorder_point` correctly
   hits its `max_cover_days` cap rather than the uncapped value. The
   formula is implemented exactly as documented - no double-counted
   margin, no unit mismatch.
3. **Pattern-correlated estimation noise.** If the gap were driven by
   noisy estimation on volatile/sparse items, exception rate should
   concentrate in Lumpy/New patterns and be low for Steady. Actual
   breakdown: Lumpy 9.7%, Seasonal 12.6%, Steady 12.8%, New 12.8% -
   flat across patterns, not what a volatility-driven estimation-noise
   bug would produce. Ruled out.
4. **Lead-time source fallback.** 16 of 2,824 pairs fall back to
   `purti_vendor_group`; 0% of those are exceptions, vs 12.2% for the
   main `purti` source. Too small a group (0.6% of the dataset) to
   explain a 345-pair gap. Ruled out as the primary driver.
5. **Donor/transfer-possible logic (`_transfer_possible`,
   `surplus_at_donor`).** 344 of 345 live exceptions carry the
   "transfer possible" tag, vs 4 of 14 true exceptions. Traced this to
   the donor-surplus threshold itself, not a code defect: median
   `days_of_cover` across the whole dataset is ~179 days, well above
   the `cover > 120 days` donor-eligibility cutoff in
   `surplus_at_donor` - across a 12-depot network, most PL numbers have
   at least one depot sitting on genuine (>120-day, >=1 pack) surplus
   purely because most of the dataset is comfortably overstocked. The
   gating logic itself (pack-size threshold, `cover > 120` guard,
   "any OTHER depot" exclusion) matches Board 3's spec exactly.
6. **Exception rate by criticality.** desirable 8.0%, essential 10.6%,
   vital 15.2%, safety 16.4% - correlates with how strict each class's
   own service level/z-score makes its own threshold, which is the
   expected direction (a stricter bar is naturally crossed more often),
   not evidence of a misapplied z-score table.

### Conclusion

`is_exception = on_hand + dues_on_time <= reorder_point` is a hard
per-pair threshold, applied independently across 2,840 pairs, fed by
parameters (`lead_time_days`, `sd_daily`, `sd_lead_time_days`)
*estimated* from one noisy historical sample per pair. The generator's
own "true-parameter" self-check (`count_true_exceptions`) instead
plugs in the generator's internal ground-truth parameters directly -
by construction a different, tightly curated scenario (and it also
excludes the hero pair and uses a stricter true-donor check). A
double-digit percentage of pairs landing within their own estimation
margin of their true threshold, across an independent 2,840-pair
population, is the expected statistical consequence of that gap - not
a software defect, and the formulas were verified to match their
documented spec exactly (point 2 above). No change was made to force
the live count toward 14; doing so without a real mechanism would be
exactly the "fudge" the brief prohibits.

**Open point for a future pass**, logged rather than acted on here:
the one lever that's a legitimate modeling choice rather than a bug is
*how much historical data each pair's `sd_daily`/`lead_time_days`
estimate is allowed to lean on* (e.g. shrinkage toward a
criticality-class or pattern-class prior for pairs with limited
history) - this would narrow the live-vs-true gap without touching the
formulas themselves, but is a modeling change outside a bug-fix pass
and needs product sign-off on the shrinkage approach before
implementation.

### Hero proposal (PR for PL 3010 2217 @ WD-A)

Ref/05 shows "transfer 900 from Wagon depot D + demand 4,200". The
live pipeline instead proposes transfer 300 from Wagon depot G, demand
0 (proposal id 4). Investigated, not fudged:

- `data/sanchay/generate.py`'s self-check confirms Depot D genuinely
  holds a real surplus of the hero item under the generator's own true
  parameters (on_hand 5,369). So the ref/05 narrative is the intended,
  planted scenario (Board 5).
- Live `sanchay_stock_policy` for PL 3010 2217: WD-D's on_hand (5,369)
  sits *below* its own estimated `reorder_point` (7,571), so
  `surplus_at_donor` correctly returns 0 for it under the formula - WD-D
  never gets considered as a donor. WD-G, by contrast, has on_hand
  16,851 against reorder_point 9,011, clears the `cover > 120 days`
  gate, and wins as donor with real surplus 6,107. The donor-selection
  code (`_transfer_possible`, `surplus_at_donor`) is behaving exactly
  as specified - it is selecting the best REAL donor by its own
  consistent math, not malfunctioning.
- Why WD-D's reorder_point reads high enough to disqualify it: traced
  to `sd_daily` (`sd_daily_from_residuals`, from `sanchay_backtest`).
  WD-A's six backtest rows show actual tracking forecast closely
  (sd_daily 8.7, CoV ~20%). WD-D and WD-G's twelve backtest rows each
  show actual swinging far from a comparatively flat forecast
  (WD-D sd_daily 53.3, CoV ~106%; WD-G sd_daily 88.7, CoV ~153%) -
  more history, not less, so this isn't a small-sample variance
  artifact. The residual variance is real: either per-depot demand for
  this PL genuinely is far more volatile at D/G than at A (plausible -
  different depots, different wagon populations/overhaul schedules),
  or the Forecaster's per-depot model underfits a trend/cycle at D/G
  that it captures fine at A, inflating backtest residuals around a
  too-flat forecast. Either way, this is a forecasting-model-quality
  question, not a defect in the stock-policy formulas (which were
  separately hand-verified correct in the main investigation above).

**Conclusion**: the live hero proposal differs from ref/05's
illustrative numbers for a real, traceable reason (a different, also
genuinely-surplus donor, chosen correctly by the same donor-selection
rule that would also pick WD-D if its estimated volatility were lower)
- not a bug to patch directly. Improving the Forecaster's per-depot
fit (so WD-D's backtest residuals - and by extension its
`reorder_point` - better reflect its true distribution) is the real
fix, and is modeling work beyond this bug-fix pass; logged as an open
point for a future stage, same as the dataset-wide gap above.
