# Forecast evaluation protocol

Fixed 2026-10-22, before any model was fitted.
Any change after this date must be recorded as a dated amendment, not an edit.

## Target
Canopy **fraction** = estimated canopy area / (habitat pixels x 900 m^2), per site-quarter.
Dimensionless, in [0, 1]. Reported back as m^2 by multiplying the exact per-site constant.
Rationale: site size explains 55% of the variance in log canopy AREA but only 9% of the
variance in canopy FRACTION, so area as a response would bury kelp dynamics under a
site-size confound (D-012 as revised).

## Primary metric
**MAE (mean absolute error) on canopy fraction**, pooled over all evaluated site-quarters.
Chosen because the target is 30% exact zeros with a positive part spanning five orders of
magnitude. MAPE is undefined on zeros. RMSE would let a few dozen high-cover rows decide
the ranking of all twelve configurations.

## Primary summary
**Skill score = 1 - MAE_model / MAE_benchmark**, against the best naive benchmark as
selected on DEVELOPMENT data only and then fixed.

## Supporting metrics
- RMSE on fraction - sensitivity to catastrophic errors that MAE can hide.
- MAE on canopy area in m^2 - the conservation-relevant magnitude; weights large sites more.
- MAE stratified by canopy level, with a separate zero / depleted stratum.
- Bias (mean signed error), to detect systematic over- or under-prediction.

## Error aggregation
Pooled over site-quarters for the headline number. Per-site and per-quarter errors are
retained because the dependence-aware uncertainty estimate is built from those blocks.

## Pre-declared threshold for practical significance
A **>= 5% relative reduction in MAE versus the unweighted model of the same family**.
Stated honestly: there is no established threshold in this literature. This number is a
stake in the ground chosen in advance, not a standard. The observed effect size and its
uncertainty are reported regardless of whether it clears the line.

## Common evaluable set
Every method - all three benchmarks and all twelve configurations - is scored on exactly
the same rows. A site-quarter is evaluable only if the target quarter, the preceding
quarter, the same quarter one year earlier, and >= 2 prior same-season observations are
all available. Development window: 31,898 site-quarters, 90.3% of the 2002-2009 span in
which all four inputs can exist.

## Benchmarks, scored on development data
| benchmark | MAE (fraction) | RMSE | MAE (m^2) | bias |
|---|---|---|---|---|
| site-season mean (expanding) | 0.04275 | 0.07652 | 12,688 | -0.00757 |
| same quarter last year | 0.05025 | 0.09275 | 15,293 | -0.00224 |
| persistence (previous quarter) | 0.06110 | 0.11225 | 17,708 | +0.00171 |
| (floor) development median constant | 0.05353 | 0.10933 | 15,417 | -0.04518 |
| (floor) always zero | 0.05498 | 0.11374 | 16,154 | -0.05498 |

**Reference benchmark: the expanding site-season mean**, MAE 0.04275. Computed at each
origin from that site's observations of that same quarter-of-year in earlier years only.

Note: persistence scores WORSE than predicting zero everywhere. Under investigation; the
working hypothesis is that MAE rewards central predictions while persistence inherits the
full volatility of a heavily zero-inflated, right-skewed series.
