# Similarity weighting design

Fixed 2026-10-22, before any weighted model was fitted.

## What weighting means here
Weighting controls how strongly each TRAINING OBSERVATION influences the fitted model.
It does not assign coefficients to variables. Weights are TARGET-SPECIFIC: they depend on
which site is receiving the forecast, so a separate model is fitted per forecast-receiving
site. A single coastwide weight vector would be nested by a pooled model carrying latitude
and site descriptors, guaranteeing a null by construction.

## One formula, four configurations
    w_ij = exp(-(d_geo_ij / h_geo)^2) * exp(-(d_env_ij / h_env)^2)

i = target site, j = the training observation's site, h = bandwidth.

| configuration | h_geo | h_env |
|---|---|---|
| unweighted    | inf   | inf   |
| geographic    | finite| inf   |
| environmental | inf   | finite|
| combined      | finite| finite|

The unweighted model is the LIMITING CASE, not a separate model: as bandwidth grows every
weight approaches 1 and the fit converges on the pooled fit. This satisfies the brief's
requirement for a near-unweighted option intrinsically, and gives a correctness test --
fitting at h = 10,000 km must reproduce the unweighted fit to machine precision.

## Specifics
- **Geographic distance**: haversine great-circle km between site centroids. LIMITATION:
  straight-line distance ignores coastal geometry, so sites on opposite sides of a peninsula
  look close while being ecologically separated. Along-coast distance is undefined between
  islands and the mainland, and islands are in scope, so straight-line is the only metric
  that applies uniformly to all 1,088 sites.
- **Environmental descriptors**: typical SST, seasonal temperature range, wave exposure.
  NOT YET ACQUIRED -- the environmental arm is deferred until its own audit.
- **Scaling**: each descriptor standardised to zero mean / unit variance using
  TRAINING-WINDOW statistics only, then Euclidean distance in that space. Unscaled
  descriptors would let the one measured in larger numbers dominate for no reason.
- **Kernel**: Gaussian. Weight decays smoothly; no site is hard-excluded.
- **Combination**: product of the two kernels. An observation must be similar on BOTH axes
  to earn high weight in the combined configuration.
- **Target site's own history**: at zero distance the kernel gives weight exactly 1, the
  maximum, automatically. No additional boost -- any extra multiplier would be arbitrary.
- **Unequal observations per site**: weights apply to OBSERVATIONS, not sites. Measured
  spread: min 1, p10 14, median 31, p90 31, max 31 of a possible 31. The 2.2-fold spread
  across 90% of sites runs in the harmless direction (poorly observed sites have LESS
  influence), so no per-site normalisation is applied.
- **Bandwidth grid**: 20, 50, 125, 300 km, justified from the measured radius table
  (median neighbours 50 / 129 / ~320 / ~750 of 1,088). Below ~10 km some targets have
  fewer than three neighbours and the fit would degenerate.

## Concentration diagnostic
Effective sample size, ESS = (sum w)^2 / sum w^2, computed over OBSERVATIONS and over
DISTINCT SITES (after summing each site's weights). ESS equals the count under equal
weights and 1 when all weight sits on one unit. Reported as a distribution across targets
for every bandwidth; a target whose site-level ESS falls below ~10 is flagged as
over-concentrated. This makes "how local is this model" a measured quantity.

## How weights enter each family (all verified to accept sample_weight, D-011)
- ElasticNet: weights scale each residual's contribution to the squared-error objective.
  Exact and transparent.
- RandomForestRegressor: weights affect both split selection and leaf averages, and
  interact with bootstrap resampling, so the effect is real but less transparent.
- HistGradientBoostingRegressor (absolute-error loss): weights scale each observation's
  contribution to the weighted median computed in each leaf.

## Compute
- PRIMARY LEVER: truncate the kernel at 3 bandwidths, where weight falls below
  exp(-9) ~ 1.2e-4. Standard in locally weighted fitting; preserves the method exactly,
  since every target site still gets its own model.
- SECONDARY, only if needed: evaluate weights at ~200 target neighbourhoods instead of
  1,088 sites, adopted ONLY after measuring the approximation error against ungrouped fits.
- Tuning is cut first if hours run short, per the brief.

## Implementation order
Geographic arm first. It exercises the whole machinery -- kernel, truncation, ESS
diagnostics, sample_weight plumbing, runtime -- on a distance we already trust. Adding the
environmental kernel later is one multiplication. Doing it the other way round means
debugging new machinery and new data at the same time.
