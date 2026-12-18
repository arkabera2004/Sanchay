# Benchmark — Monash car parts dataset

Round 4 R11: validates R6's rolling-origin model selection against 2,674 real
intermittent monthly series (car parts sales, Jan 1998-Mar 2002), not just
synthetic demo data. Source: https://zenodo.org/records/4656021
(`car_parts_dataset_without_missing_values.tsf`).

Series scored: 2674

## Mean MASE per model (series where MASE is defined)

| Model | Mean MASE |
|---|---|
| TSB | 0.7643 |
| ADIDA | 0.7799 |
| SeasonalNaive | 0.8217 |
| AutoETS | 0.848 |
| CrostonClassic | 1.2759 |

## Win counts (lowest MASE, WAPE fallback — same rule as `pick_winner`)

| Model | Wins |
|---|---|
| SeasonalNaive | 1331 |
| TSB | 502 |
| CrostonClassic | 407 |
| AutoETS | 256 |
| ADIDA | 178 |
