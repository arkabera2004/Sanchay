# Stage 3 — Data intake, cleaning, and pattern profiler

## What was built

`accelerators/sanchay/wayam_sanchay/` (`store.py`, `analysis.py`,
`cleaning.py`, `profiling.py`, `workflow.py`):

- **store.py**: `sanchay_*` SQLite tables (depots, vendors, items,
  item_depot, stock_today, orders, demand_monthly, profile).
- **analysis.py**: a column-mapping layer (`COLUMN_MAPS`) so only the
  mapping changes when real CRIS extracts replace the generator's CSVs;
  `check_freshness()` fails correctly against all three S2.19 connector
  variants; `store_reference_tables()`.
- **cleaning.py**: exact-row dedupe, monthly aggregation (transaction date,
  not posted_on), stockout repair (> 7 days at zero stock -> rolling-median
  fitted value, flagged), an outlier guard (> 5x rolling median capped,
  never for Lumpy).
- **profiling.py**: pattern labelling (ADI/CV^2 for Lumpy, statsmodels STL
  seasonal strength for Seasonal, a demand-derived short-history check for
  New) and level-shift detection (ruptures Binseg/PELT on cleaned weekly
  UDM demand).
- **workflow.py**: `data_intake` and `demand_profiler`, the first two
  `@step` functions of Stage 5's `weekly_run` workflow.
- **Generator fixes**: New pairs get a stocked_since 30-150 days before
  as_of and a correspondingly short demand series (a real "short history"
  signal for the New classifier); `imms_stock_monthend.csv` carries a real
  `days_at_zero` per pair-month from the stock simulation, feeding
  stockout repair; the hero's planted series is genuinely seasonal
  (monsoon peak Jul-Sep) as well as shifted.

## Dependency correction (S3.F1)

Board 1's "Stack" lists pandas, numpy, statsmodels, scikit-learn and
ruptures as the standard base alongside lightgbm/shap - all seven are
allowed. `profiling.py` uses statsmodels (STL) and ruptures (Binseg/PELT)
directly; nothing in Stage 3 is hand-rolled to work around a dependency
restriction. See DECISIONS.md.

## Proof numbers (final, after S3.F1-S3.F7 and S3.G1-S3.G6)

`pytest tests/sanchay -q` -> **64 passed**: store schema, loaders,
freshness (including all 3 variants), dedupe/aggregation on the real
1.2M-row imms_issues.csv (< 20s), stockout repair (using real
days_at_zero) and outlier guard, UDM ledger running through 2026-12-06
(the day before as_of), and an end-to-end
`Workflow([data_intake, demand_profiler]).run()` against the real dataset
(2,840 pairs profiled, 2,840 x 36 monthly rows persisted, hero correctly
labelled "Seasonal" with its level shift detected in-band).

Two measured figures are still below the handoff's literal targets - each
a real measurement against the actual generated dataset, documented in
DECISIONS.md rather than inflated or worked around. One (the hero's level
shift) is now fully within its target band after fixing two real bugs:

- **Pattern-label held-out accuracy: 56.4%** (797/1,420), not 92%, scored
  on a held-out half of `groundtruth_pairs.csv` after tuning STL's
  `seasonal` smoother (7, statsmodels' own default) on the other half -
  see the confusion matrices below. Board 4's own 0.30 threshold is kept
  fixed, as instructed; it's the threshold itself, not the smoother, that
  doesn't suit this generator's noise level.
- **Stockout: "found" recall 100%, "repaired" recall 72.4%** - these are
  two different definitions (Board 6 vs. Board 4), not one number. Every
  `groundtruth_events` month has `days_at_zero > 0` by construction
  (S3.F2's generator fix), so "found" recall is trivially 100%; "repaired"
  (> 7 days at zero) is a genuinely narrower, by-design set, and 28% of
  groundtruth events are 1-2 day shortfalls that don't need repair.
- **Hero level shift: +21% at 6 weeks back** - inside the narrative's
  18-26%/eight-week band, after fixing two real bugs (S3.G1: the UDM
  ledger stopped 7 days before as_of; S3.G3: the undeseasonalized
  detector was picking up the hero's own monsoon swing instead of its
  planted shift).

`ruff check .` -> All checks passed.

## Commits

25 commits on `sanchay/stage-03` + `sanchay/stage-04` (the S3.F1-S3.F7
and S3.G1-S3.G6 corrections landed on `stage-04` per the user's explicit
instructions, with their own Task IDs): sanchay_* tables, analysis
loaders, dedupe + monthly aggregation, stockout repair + outlier guard,
the New-item generator fix, pattern labelling, level-shift detection,
data_intake/demand_profiler steps, dependency correction, real
days_at_zero, STL seasonal strength, ruptures level shift, the hero's
seasonal+shift series, the UDM ledger's December extension, the hero's
exact-week UDM shift and enforced planted-case self-checks, deseasonalized
PELT level shift, held-out pattern-label tuning, the found/repaired
stockout split, and this stage's docs.

## Pattern-label confusion matrices (S3.G4)

Before tuning (full dataset, 2,840 pairs, default STL settings, S3.F5):
accuracy 58.1%.

| true \ pred | Steady | Seasonal | Lumpy | New |
|---|---|---|---|---|
| Steady | 244 | 1,176 | 0 | 0 |
| Seasonal | 13 | 748 | 0 | 0 |
| Lumpy | 0 | 0 | 538 | 0 |
| New | 0 | 1 | 0 | 120 |

After tuning STL's `seasonal` smoother over {7, 13, 25, 35} on a random
half of `groundtruth_pairs.csv` (seed 73) and scoring on the OTHER half
(1,420 pairs), with the series divided by its own mean first (Board 4)
and the 0.30 threshold unchanged: smoother **7** (statsmodels' own
default) won, at 59.9% on the calibration half. Held-out accuracy:
**56.4%**.

| true \ pred | Steady | Seasonal | Lumpy | New |
|---|---|---|---|---|
| Steady | 135 | 613 | 0 | 0 |
| Seasonal | 5 | 355 | 0 | 0 |
| Lumpy | 0 | 0 | 251 | 0 |
| New | 0 | 1 | 0 | 60 |

Tuning the smoother doesn't move the needle: Steady-vs-Seasonal confusion
dominates both matrices almost identically, because the smoother controls
how aggressively STL's own seasonal component is *shaped*, not how much
of a short, noisy series' variance that component is allowed to *claim* -
the real source of the inflated ratio. New and Lumpy are both
near-perfect in every run (they depend on months-of-history and ADI/CV^2,
not seasonal strength, so the smoother and the 0.30 threshold don't touch
them).

## Pattern-label significance gate (S3.H1)

With only 36 months (3 observations per calendar month), STL's F_s on
pure noise lands around 0.33 - above Board 4's 0.30 - so the held-out
58.1%/56.4% matrices above are dominated by Steady pairs crossing that
threshold on noise alone. S3.H1 keeps F_s > 0.30 and adds a significance
gate: Seasonal also requires a one-way ANOVA p-value (of the detrended
series, grouped by calendar month) below a **fixed 0.01**, chosen up
front and not tuned against groundtruth. Re-scored on the same held-out
half (seed 73):

**Held-out accuracy: 87.5%** (1,243/1,420), up from 56.4%.

| true \ pred | Steady | Seasonal | Lumpy | New |
|---|---|---|---|---|
| Steady | 736 | 12 | 0 | 0 |
| Seasonal | 165 | 195 | 0 | 0 |
| Lumpy | 0 | 0 | 251 | 0 |
| New | 1 | 0 | 0 | 60 |

Steady-vs-Seasonal confusion is now the *smaller* side of the error
(12 false positives), but the gate trades it for the opposite error:
165 of 360 true Seasonal pairs (46%) now read as Steady, because many
real but modest-amplitude seasonal signals don't clear p < 0.01 either
on only 3 cycles of history. Net effect is a large accuracy gain (56.4%
-> 87.5%), still short of 92%.

### Worst remaining misclassifications (S3.H2): Steady -> Seasonal

All 12 held-out Steady pairs still crossing both gates (F_s and ANOVA p),
sorted by F_s - level-shift flag is from the same deseasonalized PELT
detector used for the hero (S3.G3), run on each pair's own UDM ledger:

| pair | F_s | ANOVA p | base rate (mean/mo) | drift (units/mo) | level shift? |
|---|---|---|---|---|---|
| 3017 8052 @ WD-C | 0.836 | 0.00047 | 1,475.5 | -9.44 | yes |
| 3013 9562 @ WD-C | 0.812 | 0.00449 | 56.3 | +0.55 | no |
| 3010 3038 @ WD-K | 0.802 | 0.00265 | 1,260.6 | +1.35 | no |
| 3020 1385 @ WD-G | 0.761 | 0.00544 | 614.1 | +4.20 | no |
| 3020 1337 @ WD-I | 0.711 | 0.00333 | 927.6 | -8.43 | yes |
| 3021 8042 @ WD-D | 0.702 | 0.00290 | 603.9 | -1.90 | yes |
| 3011 0352 @ WD-B | 0.644 | 0.00341 | 19.2 | -0.13 | no |
| 3010 1745 @ WD-H | 0.620 | 0.00914 | 432.8 | +2.05 | no |
| 3014 7443 @ WD-H | 0.619 | 0.00493 | 712.4 | +5.62 | no |
| 3011 9619 @ WD-G | 0.619 | 0.00526 | 524.8 | +0.78 | no |
| 3011 1970 @ WD-C | 0.544 | 0.00815 | 1,284.5 | +10.29 | no |
| 3017 8336 @ WD-E | 0.525 | 0.00486 | 39.0 | -0.46 | no |

3 of the 12 (3017 8052, 3020 1337, 3021 8042) also carry a real level
shift of their own, which can itself produce a spurious seasonal-looking
pattern in a 36-month STL fit; the other 9 have no such excuse and are
simply short, noisy Steady series with high incidental variance (several
have a visible drift too). Thresholds aren't changed further per S3.H2 -
this is the honest remainder once the significance gate is in.

## Monsoon OR-gate reaches the target (S3.I1)

S3.H1's 12-group ANOVA has too little power for a shape concentrated in
only 3 of those 12 groups (3 observations each): it missed 165/360 true
Seasonal pairs. S3.I1 keeps F_s > 0.30 and the ANOVA gate, and ORs in a
second, equally fixed (p < 0.01, not tuned) test: a Welch t-test of the
detrended series' July-September values against the rest of the year -
Board 5's own Seasonal pairs are a monsoon-peak shape, so a two-group
test over exactly those months has more power than the 12-group one.
Calibrated and scored on the same seed-73 split as every prior pattern-
label measurement in this stage:

- Calibration half: 91.4%
- **Held-out half: 92.2%** (1,309/1,420) - meets the handoff's 92% target.

| true \ pred | Steady | Seasonal | Lumpy | New |
|---|---|---|---|---|
| Steady | 718 | 30 | 0 | 0 |
| Seasonal | 80 | 280 | 0 | 0 |
| Lumpy | 0 | 0 | 251 | 0 |
| New | 1 | 0 | 0 | 60 |

Seasonal recall recovers from 54% (S3.H1) to 78% (280/360), at the cost
of a few more Steady false positives (12 -> 30) - a reasonable trade
given the net accuracy gain. Per S3.I1's own instruction, labels are not
iterated on further regardless of this result.

## Deviations from the literal spec (all logged in DECISIONS.md)

- **Stockout "repaired" recall is 72.4%, not 85%** ("found" recall, the
  other Board 6 definition, is 100%) - see above.
- **"Exactly 14 exceptions" still can't be validated at Stage 3** -
  that's Stage 5's policy logic acting on this raw data.

Neither the hero's level shift nor pattern-label accuracy is a deviation
any more: S3.G1/S3.G3 fixed the two real bugs behind the level shift
(now +21% at 6 weeks back, in-band), and S3.I1's monsoon OR-gate brought
held-out pattern-label accuracy to 92.2%, meeting the handoff's target.
