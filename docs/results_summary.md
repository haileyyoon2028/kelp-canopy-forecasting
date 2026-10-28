# Results summary

Canopy-forecasting experiment on 1,088 California kelp sites, Landsat quarterly
canopy from SBC LTER knb-lter-sbc.74 revision 16. Target: canopy fraction one
quarter ahead. Primary metric: mean absolute error. Practical-significance
threshold declared in advance: 5% relative MAE reduction versus the unweighted
model of the same family.

## Design

Three model families (regularized linear, random forest, gradient boosting) x
four training approaches (unweighted, geographic similarity, thermal similarity,
combined) = 12 configurations, all run. Windows: development 2000-2009,
calibration 2010-2013, frozen test 2014-2019 (sealed until 27 Oct 2026).

## Headline result: regularized linear model, mainland, combined kernel (125 km x 1.0 sd)

| window | effect vs unweighted | status |
|---|---|---|
| development 2006-2009 | +5.64% | fitted here |
| calibration 2010-2013 | +4.83% | out of sample |
| frozen test 2014-2019 | +6.05% | out of sample, sealed |

Frozen-test 95% intervals from a block bootstrap (4,000 resamples):
site blocks [+5.18, +6.94], year-quarter blocks [+3.11, +8.67]. The effect is
clearly positive; it exceeds the 5% threshold under spatial resampling but not
certainly under the more conservative temporal scheme.

## Pooled frozen-test result (primary, pre-registered comparison)

| family | config | unweighted MAE | weighted MAE | change |
|---|---|---|---|---|
| regularized linear | cmb300 | 0.029785 | 0.029065 | +2.42% |
| random forest | cmb300 | 0.023026 | 0.022384 | +2.79% |
| gradient boosting | bw300 | 0.019133 | 0.018932 | +1.05% |

No pooled result reaches the 5% threshold.

## Islands

The island penalty is real and period-conditional. Same configuration, island
stratum: development -7.53%, calibration -5.79%, frozen test +0.11%
(95% CI [-1.44, +1.61], indistinguishable from zero).

Measured cause of its disappearance: island canopy collapsed with the 2014-2016
marine heatwave. Island mean canopy fraction fell from 0.04548 (2013) to 0.00757
(2014), a six-fold drop; exact zeros rose from 20% to 49%; the 95th percentile
halved. Island sites went from 1.13x harder than mainland on development to
0.68x as hard on test. A depleted forest is easy to forecast.

## Registered predictions

| id | prediction | outcome |
|---|---|---|
| D-029 | weighting helps MORE at islands | REFUTED, opposite direction |
| D-035 | relative gain largest for the linear family, smallest for boosting | UPHELD in all three arms and on the frozen test (+4.39 / +2.79 / +1.05) |
| D-042 | thermal weighting beats geographic at islands; little difference on mainland | mainland clause UPHELD (within 0.07-0.59 pp); island clause REFUTED |
| D-043 | combined kernel differs from neither single arm | UPHELD (8 of 9 cells within 0.35 pp); the wider-optimum half only partly held |

Three proposed explanations for the island penalty were tested and refuted:
neighbourhood sparsity (neighbour count correlates POSITIVELY with harm, because
at wide radii it measures centrality in the Bight, not isolation), the choice of
similarity metric (two definitions give the same result), and effective sample
size (at matched ESS, mainland sites gain +11.75% where island sites lose
-2.88%). No fourth explanation is offered.

## Deployable model

Gradient boosting, unweighted, trained on all history up to the forecast quarter.
Chosen on absolute accuracy, not on the weighting result: the +6.05% headline
belongs to the linear model, which is the least accurate family built. Weighting
is not recommended for the deployed model because its benefit reversed sign
between the two out-of-sample windows (+1.05% on test, -0.68% in calibration).

Frozen-test performance, 23,291 site-quarters at 1,087 sites:

- mean absolute error 0.01913 = 4,556 m2 of canopy per site-quarter
- naive benchmark (expanding site-season mean) 0.03871 = 9,216 m2; model 50.6% better
- R-squared 0.637, Pearson r 0.801, Spearman r 0.734
- 75.7% of forecasts within 0.02 canopy fraction (benchmark 49.3%)
- 56.0% within 0.005 (benchmark 20.0%)

Caveat on the benchmark comparison: test models train on 12-17 years of history
against development's 3-7, so part of the gap is training data rather than method.
The weighted-versus-unweighted comparison is unaffected, since both arms see
identical data.

## Principal limitation

Error concentrates where kelp matters most, and the bias changes sign.

| actual cover | % of rows | % of all error | bias relative to truth |
|---|---|---|---|
| exactly 0 | 41.7% | 5.3% | - |
| 0-0.01 | 26.3% | 12.8% | +253% |
| 0.01-0.05 | 16.0% | 18.7% | +17% |
| 0.05-0.15 | 10.1% | 26.3% | -24% |
| > 0.15 | 5.9% | 37.0% | -37% |

The densest forests are under-predicted by about a third. For conservation
triage this is the wrong direction: the model under-ranks the most valuable
sites. Reported performance also applies only to WELL-OBSERVED quarters, since
target-quarter satellite coverage determines label eligibility (D-019).

## Data not used, and why

- CDIP MOP wave model: excluded by a gate written before the check. Its
  alongshore transects cover fifteen mainland counties and no Channel Island,
  and the islands were the only reason to want it.
- Reef Check urchin surveys: cannot be a model input. Surveys are annual and
  summer-clustered at 109 sites, covering 425 of 26,496 test site-quarters
  (1.6%). A model requiring a value for every forecast cannot use a predictor
  missing 98.4% of the time. Retained as a possible closing diagnostic of
  over-prediction, not as a feature.
