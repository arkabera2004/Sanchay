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

## Proof numbers

`pytest tests/sanchay -q` -> **63 passed**: store schema, loaders,
freshness (including all 3 variants), dedupe/aggregation on the real
1.2M-row imms_issues.csv (< 20s), stockout repair (now using real
days_at_zero) and outlier guard, and an end-to-end
`Workflow([data_intake, demand_profiler]).run()` against the real dataset
(2,840 pairs profiled, 2,840 x 36 monthly rows persisted, hero correctly
labelled "Seasonal").

Three measured figures are below the handoff's literal targets - each is
a real measurement against the actual generated dataset, documented in
DECISIONS.md rather than inflated or worked around:

- **Pattern-label accuracy: 58.3%** (1,615/2,840) against
  `groundtruth_pairs.csv`, at Board 4's own STL threshold (seasonal
  strength > 0.30). STL's raw ratio (no bias correction) misclassifies
  most Steady pairs as Seasonal on a short, noisy series - not a target
  to chase by retuning 0.30, per S3.F5's own instruction.
- **Stockout-repair recall: 72%** against `groundtruth_events.csv` at
  Board 4's 7-day repair threshold. 28% of groundtruth events are 1-2 day
  month-end shortfalls that don't need repair.
- **Hero level shift: ~30%**, detected 21 weeks back - not the
  narrative's 18-26% in the last six weeks. The hero's own monsoon
  seasonality (added in S3.F4) is comparable in size to its planted
  shift at weekly resolution, so ruptures' single best global split
  lands near where the seasonal high period starts rather than the
  narrower six-week shift window.

`ruff check .` -> All checks passed.

## Commits

16 commits on `sanchay/stage-03` + `sanchay/stage-04` (the S3.F1-S3.F7
corrections landed on `stage-04` per the user's explicit instruction, with
their own Task IDs): sanchay_* tables, analysis loaders, dedupe + monthly
aggregation, stockout repair + outlier guard, the New-item generator fix,
pattern labelling, level-shift detection, data_intake/demand_profiler
steps, dependency correction, real days_at_zero, STL seasonal strength,
ruptures level shift, the hero's seasonal+shift series, this stage's docs.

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

## Deviations from the literal spec (all logged in DECISIONS.md)

- **Pattern-label accuracy is 58.3%, not 92%** - see above.
- **Stockout-repair recall is 72%, not 85%** - see above.
- **Hero's detected level shift is ~30% at 21 weeks back, not 18-26% at
  six weeks** - see above.
- **"Exactly 14 exceptions" still can't be validated at Stage 3** -
  that's Stage 5's policy logic acting on this raw data.
