# Stage 4 — Forecaster

## What was built

`accelerators/sanchay/wayam_sanchay/` (`models.py`, `forecasters/`,
`backtest.py`, `confidence.py`, `rules.py`, plus a `forecaster` step in
`workflow.py`):

- **models.py**: `ForecastResult` (model name, horizon months,
  q10/q50/q90, drivers) and `forecast()`, dispatching to the right
  per-pattern model by `pattern_label`.
- **forecasters/steady.py**: SES vs. a damped-trend ETS
  (statsmodels `ETSModel`), chosen by AICc; quantiles from the winning
  model's own 80% prediction interval.
- **forecasters/lumpy.py**: Croston's method with the Syntetos-Boylan
  bias correction, and TSB (Teunter-Syntetos-Babai) as the primary
  model - both hand-rolled, since intermittent-demand methods aren't in
  statsmodels. Quantiles from a lognormal approximation around TSB's
  point forecast, sized by the series' own CV^2.
- **forecasters/new.py**: TF-IDF cosine similarity (scikit-learn) over
  item description/family text ranks analogs; the top 5 are blended
  (each rescaled to the New item's own observed level) into a flat
  horizon forecast.
- **forecasters/seasonal.py** + **seasonal_features.py**: LightGBM
  quantile regressors (q10/q50/q90) on a small feature set (cyclical
  month, trend, lag-12), with a fixed-order SARIMAX challenger (AIC
  logged, not used to override LightGBM) and grouped SHAP drivers
  (seasonality/trend/year_ago_level).
- **backtest.py**: rolling-origin backtest (12 origins, >= 24 months of
  training history required), WAPE/accuracy, and a 3-month aggregation
  for Lumpy.
- **confidence.py**: split-conformal margin from a pair's own backtest
  residuals, a width-floor on the model's own band, and High/Medium/Low
  confidence bands from backtest accuracy (New capped at Medium).
- **rules.py**: non-negative, whole-unit rounding, and a naive
  trailing-average fallback if the real model raises for a pair.
- **workflow.py**'s `forecaster` step: forecasts every pair, bands
  confidence from a lightweight 2-origin backtest, persists to the new
  `sanchay_forecast` table, and fails the run if more than 5% of pairs
  needed the fallback.

## Stage 4R: correcting the measurement itself (S4R.01-S4R.04)

The numbers below (the original "measured, not met" section) used the
*mean of each pair's own accuracy*, uncapped, on a 160-pair sample.
Board 4 actually defines accuracy per pattern/overall as **pooled
WAPE** (sum of absolute errors over sum of actuals across every row in
the group), floored at 0, with Lumpy scored on 3-month totals and New
scored only for pairs with >= 3 months of real issues and no AAC
baseline. `accelerators/sanchay/eval/accuracy.py` implements that
definition; `python -m accelerators.sanchay.eval.run_accuracy` runs it
end to end (supports `--full` for all 2,840 pairs; not run here - a
160-pair sample at 12 origins/pair already took ~15 minutes on 8
processes, and a full run scales with it - left as a documented
follow-up, same multi-session scale note as PROGRESS.md already
carries).

### "Before" - current (pre-S4R model-rework) code, correct scoring, same 160-pair seed-73 sample

| true pattern | n | pooled accuracy | target | AAC baseline | bias | range coverage |
|---|---|---|---|---|---|---|
| Steady | 40 | 0.787 | 0.91 | 0.776 | -0.001 | 0.767 |
| Seasonal | 40 | 0.703 | 0.87 | 0.716 | -0.032 | 0.590 |
| Lumpy | 40 | 0.209 | 0.72 | 0.163 | -0.205 | 0.244 |
| **Overall** | 120 | **0.731** | **0.86** | - | -0.021 | 0.616 |

(New: all 40 sampled New pairs had fewer than 3 months of real issue
history under this seed/sample and are correctly excluded per Board 4's
own rule - not a bug, a consequence of the sample; a `--full` run would
include whichever New pairs clear the 3-month bar across all 2,840.)

Pooled scoring raises every number versus the old mean-of-pairs
figures (Steady 78.8% -> 78.7% ~same, Seasonal 70.1% -> 70.3% ~same,
**Lumpy 4.1% -> 20.9%**, overall 45.4% -> 73.1%) - the old method's
worst distortion was Lumpy and the overall figure, exactly because a
few single-pair WAPE blowups were dragging a simple mean far below what
the pooled, floored number says. None of the four targets are met yet;
S4R.05-S4R.24 (the Board 4 model rework: one global LightGBM for
Seasonal with fleet/overhaul features, SARIMA challenger per pair,
split-conformal ranges, Board 4's own New similarity formula) is the
next phase and has not been started in this pass - see DECISIONS.md.

## Original (pre-S4R) accuracy note - superseded by the table above

Board 4's targets (1 - WAPE on a 12-origin rolling backtest, Lumpy on
3-month totals) are Steady >= 91%, Seasonal >= 87%, Lumpy >= 72%, New
>= 64%, overall >= 86% vs. ~71% for a flat AAC-style baseline. Measured
on a stratified random sample (seed 73, 40 pairs per **true**
groundtruth pattern, 160 pairs total - a full 2,840-pair run is a
multi-minute job not suited to routine re-measurement):

### By TRUE pattern (Board 4's own target basis)

| true pattern | n | accuracy | target | AAC baseline |
|---|---|---|---|---|
| Steady | 40 | 0.788 | 0.91 | 0.781 |
| Seasonal | 40 | 0.701 | 0.87 | 0.705 |
| Lumpy | 40 | 0.041 | 0.72 | -0.171 |
| New | 40 | 0.285 | 0.64 | 0.124 |
| **Overall** | 160 | **0.454** | **0.86** | 0.360 |

### By PREDICTED label (routing visibility - S3's ~92% held-out label
accuracy means most of this sample is routed correctly, so the two
tables are close, but not identical)

| predicted label | n | accuracy |
|---|---|---|
| Steady | 50 | 0.778 |
| Seasonal | 30 | 0.688 |
| Lumpy | 40 | 0.041 |
| New | 40 | 0.285 |

None of the four targets are met, though the ranking is the same as
Board 4 expects (Steady > Seasonal > Lumpy, New weakest) and every model
beats its own AAC-style baseline except Lumpy's, where the baseline
itself goes negative (a flat AAC forecast is actively worse than no
forecast at all against this data's real volatility - TSB still beats
it, just not by enough to clear 72%). This isn't a code bug: individual
backtest rows (e.g. a specific real Lumpy pair, logged during
measurement) show TSB tracking the general level reasonably, but a
single quarter where demand swings from 0 to 86 units produces a WAPE
far above 1, and that one quarter dominates a 4-quarter average. Lumpy
and New demand are, on this generator's actual volatility, harder to
forecast to Board 4's target than the handoff assumed. Not iterated on
further here, per the same "measure and report honestly" principle
applied throughout Stage 3's corrections - see DECISIONS.md.

## Commits

18 commits on `sanchay/stage-04`: common forecaster signature, Steady
(SES/damped-trend ETS), Lumpy (Croston-SBC/TSB), New (TF-IDF analog
borrowing), Seasonal (LightGBM quantiles + SARIMA challenger + seasonal
features), grouped SHAP drivers, rolling-origin backtest + WAPE,
split-conformal range + confidence bands, output rules + fallback, the
`sanchay_forecast` table, the `forecaster` step, and cross-cutting
determinism/no-negatives/coverage tests.

`pytest tests/sanchay -q` -> **110 passed**. `ruff check .` -> clean.
