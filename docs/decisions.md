# Decision log — quarterly giant kelp canopy forecasting

Append new rows as decisions are made. Never delete a row; mark it Superseded and
add the replacement, so the reasoning trail stays intact.

| ID | Date | Decision | Reason | Status |
|----|------|----------|--------|--------|
| D-001 | 2026-10-24 | Research question: can similarity-weighted training (geographic, environmental, combined) forecast next-quarter giant kelp canopy more accurately than unweighted training? 3 model families x 4 training approaches = 12 configurations, plus 3 naive benchmarks. | Supersedes earlier alternative framings. Weighting, not fixed grouping, is the comparison. | Agreed |
| D-002 | 2026-10-24 | Study region: mainland California coast, Monterey Peninsula (~36.6 N) to the California–Mexico border (~32.5 N). Offshore islands excluded. | Giant-kelp-dominated mainland coast. Spans Point Conception, so geographic and environmental similarity genuinely disagree, which the hypothesis needs. | Agreed, provisional on audit |
| D-003 | 2026-10-24 | Final site eligibility decided by species information and canopy/environmental coverage, not fixed in advance. | Satellite canopy may not separate giant from bull kelp; dominance must be established, not assumed. | Agreed |
| D-004 | 2026-10-24 | Species ambiguity handled by sensitivity analysis: repeat the comparison excluding possible-mixed-species northern sites and report whether conclusions change. External species screening attempted first if cheaply reachable. | Preserves the environmental contrast while documenting that results do not hinge on a contested boundary. | Provisional — confirm after audit |
| D-005 | 2026-10-24 | Data access assumes anonymous public sources. A free personal account is acceptable if a specific source requires one. | Reproducibility by third parties. | Agreed |
| D-006 | 2026-10-24 | macOS with Anaconda. No packages installed until the audit establishes which file formats we must read. | Speculative installs break conda environments. | Agreed |
| D-007 | 2026-10-24 | Raw data in data/raw is never edited or overwritten. All processed files must be reproducible from raw plus code. | Preserves the audit trail. | Agreed |
| D-008 | 2026-10-17 | Dedicated conda environment `kelp` (Python 3.12), registered as a Jupyter kernel. Jupyter remains in base. | Protects the Anaconda install; yields a project-specific reproducible package list; makes later installs recoverable. | Agreed |
| D-009 | 2026-10-17 | Gradient-boosted family implemented with scikit-learn HistGradientBoostingRegressor. LightGBM and XGBoost rejected. | Same algorithmic family; already available; sample_weight support verified by execution on scikit-learn 1.7.2; fewer dependencies to verify. | Agreed |
| D-010 | 2026-10-17 | Geographic distance computed with the haversine formula in numpy. geopandas rejected. | Only pairwise point distances are needed; avoids a heavy geospatial stack; keeps the distance metric explicit, which matters because it is part of the hypothesis. | Agreed |
| D-011 | 2026-10-17 | Weighting support verified empirically: ElasticNet, Ridge, RandomForestRegressor and HistGradientBoostingRegressor each accept sample_weight and produce different predictions when weighted. | Satisfies the requirement to confirm the software does what the method assumes, rather than trusting documentation. | Verified 2026-10-17 |
| D-012 | 2026-10-18 | Target variable: quarterly mean kelp canopy area in m², summed over the pixels of a site. | The product's native aggregation; no quarter construction needed, which removes a leakage pathway. Units fixed as m² of emergent surface canopy. | Agreed |
| D-013 | 2026-10-18 | A site is a 1 × 1 km coastal cell. | Published precedent chose this size because spatial synchrony of kelp decline falls off within ~200 m, so 1 km cells largely avoid spatial autocorrelation. Also supports the requirement to account for dependence between nearby sites. | Agreed |
| D-014 | 2026-10-18 | Primary data route: EDI package knb-lter-sbc.74 version 16 (free account required). Kelpwatch UI download retained as a cross-check. | Versioned, DOI-citable, frozen. Anonymous retrieval is impossible — recorded as a reproducibility limitation. | Agreed |
| D-015 | 2026-10-19 | Development 2000–2009, calibration 2010–2013, test 2014–2019. 1984–1999 retained only as a flagged lower-quality sensitivity extension. | Coverage profiling shows three measurement regimes; from 2000 every year has <2% missing and ≤13% thin with a stable median of 5–6 images. Training across the 1999 boundary would import a non-stationarity in the measurement process rather than the ecology. | Agreed |
| D-016 | 2026-10-19 | Test window stays at 2014–2019; it is not shortened to enlarge training. | It contains the 2014–2016 marine heatwave and the divergent recovery, which is where the depletion and recovery questions have answers; and test length sets the precision of the weighted-vs-unweighted comparison, which is the project's central claim. | Agreed |
| D-017 | 2026-10-19 | 2012 stays inside the calibration window, with its thinness documented (39.3% of station-quarters under 3 images vs ~7% either side) and revisited when conformal intervals are built. | Avoids reshaping windows around one year; the eligibility threshold absorbs part of it. | Agreed |
| D-018 | 2026-10-19 | Pixel-level eligibility: a pixel-quarter contributes only if passes >= 2. Sensitivity analysis at passes >= 3. | passes=1 is not a quarterly mean and its standard error is structurally zero rather than small. SE falls as 1/sqrt(n) with no elbow, so the threshold is set on bias: >=2 keeps 97.2% overall with a 6.7-point Q1–Q3 gap, while >=3 doubles that gap for a 17% SE gain. Pixel noise averages out under 1 km aggregation; seasonal bias does not. | Agreed |
| D-019 | 2026-10-19 | Lagged `passes` may be a predictor, given equally to all configurations. Target-quarter `passes` may not. Target-quarter `passes` IS used for label eligibility, which conditions the evaluation on well-observed quarters and must be stated in results. | Only information available at the forecast issue date may enter the forecast. | Agreed |
| D-020 | 2026-10-19 | Cell-level observation threshold deferred to Stage 2, after the 1 km grid exists. | Cannot be defined before cells exist. Reference point: Kelpwatch treated a cell as missing when >25% of its pixels were unobserved. | Open |
| D-020 | 2026-10-19 | CLOSED. Cell-level rule: a site-quarter counts as observed if >= 75% of the site's habitat pixels have passes >= 2. | Matches the published Kelpwatch convention; retains 95.9% of site-quarters with a 7.0-point worst seasonal spread; caps ratio-estimator extrapolation at 1.33x. Sensitivity check at 0.50. | Agreed |
| D-025 | 2026-10-19 | Site canopy area is a ratio estimator: (sum over observed pixels) x (n_total / n_observed). Unobserved site-quarters are NaN, never zero. | Summing only observed pixels implicitly treats unobserved pixels as zero canopy, violating the no-missing-as-zero rule, and biases the target downward in proportion to cloudiness — injecting a spurious seasonal and temporal signal. The estimator's assumption (unobserved pixels resemble observed ones within a site) is documented as a limitation. | Agreed |
| D-026 | 2026-10-20 | Target revised: canopy FRACTION (area / potential habitat area), reported back as m2 via the exact per-site constant. Supersedes the area target in D-012. | Site size explains 55% of variance in log canopy area but only 9% in canopy fraction, so area as a response would bury kelp dynamics under a site-size confound. Site size is retained as a PREDICTOR. | Agreed |
| D-027 | 2026-10-20 | Primary metric: MAE on canopy fraction. Supporting: RMSE on fraction, MAE in m2, stratified MAE by canopy level, bias. Reference benchmark: expanding site-season mean (dev MAE 0.04275). Pre-declared practical threshold: >=5% relative MAE reduction vs the unweighted model of the same family. Recorded in docs/metrics_protocol.md. | MAPE is undefined on 30% zeros; RMSE would let a few dozen high-cover rows rank all twelve configurations. | Agreed |
| D-028 | 2026-10-20 | Feature set frozen at 19 shared predictors. lag8 and roll4_mean retained (marginal cost 1.6% and 2.5% of rows). Season x lag interactions are a basis expansion supplied to the linear family only — no extra information. Complete-case analysis, no imputation. | Features chosen on availability and redundancy (properties of the data), not on predictive performance (which would be model selection). RandomForest and ElasticNet cannot accept missing values, and imputing canopy history would be inventing data. | Agreed |
| D-029 | 2026-10-20 | PRE-REGISTERED PREDICTION, before any weighted model is fitted: similarity weighting will improve forecasts more at island sites than at mainland sites. | The unweighted pilot achieves +12.0% skill on the mainland against +3.6% at islands, with 4.7x the bias (+0.01863 vs +0.00400), consistent with a pooled model fitted mostly on mainland observations transferring poorly to a distinct island regime. Stratified island/mainland skill differences will be reported whether or not they support this. | Registered |
| D-030 | 2026-10-20 | Gradient-boosted family trains with loss="absolute_error", matching the MAE evaluation metric. | Measured on four expanding-window folds: skill rises from +8.8% to +19.6%, bias falls from +0.0092 to -0.0032, and every stratum and every season improves, for a 6% increase in fit time. Squared-error training fits the conditional mean while MAE rewards the conditional median, and the target's mean (0.052) sits far above its median (0.0075). | Agreed |
| D-031 | 2026-10-20 | Random forest trains with criterion="squared_error". ElasticNet uses squared error inherently. Only the gradient-boosted family matches the MAE metric. | Measured scaling exponent 1.82 vs 0.82: absolute-error random forest needs ~22 min per fit at 200 trees on the largest fold, i.e. 406 h for a single arm-fold. The asymmetry is reported as a limitation: the FAMILY comparison is partly a loss-function comparison, while the weighted-vs-unweighted comparison within each family is unaffected because loss is held constant there. | Agreed |
| D-032 | 2026-10-20 | The unweighted configuration is implemented as sample_weight = np.ones(n), NEVER as sample_weight=None. All twelve configurations pass through the identical code path and differ only in weight VALUES. | Measured: with absolute_error loss, ones vs None gives a mean prediction difference of 4.7e-03 and an MAE difference of 0.000193 (0.48% relative) despite identical weights, because scikit-learn uses weighted-percentile routines once sample_weight is supplied. Comparing None against a weighted arm would attribute that artifact to weighting. ElasticNet confirms exact agreement (0.000e+00) on both ones-vs-None and scale invariance, so the weight construction itself is correct. | Agreed |
| D-033 | 2026-10-20 | RandomForestRegressor uses n_estimators=100. | Measured on the largest development fold: MAE 0.047661 / 0.047416 / 0.047326 / 0.047213 at 50 / 100 / 200 / 400 trees. Gains beyond 100 trees are 0.19% and 0.24%, below the 0.35% noise floor; the 50-to-100 gain of 0.51% is above it. Halves the dominant compute cost with no measurable accuracy loss. | Agreed |
| D-034 | 2026-10-20 | Keep early_stopping=True with a fixed random_state for all configurations, rather than early_stopping=False with a shared max_iter. | early_stopping=False is deterministic (0.000% spread over three seeds) but costs 1.3% accuracy at the default max_iter, and a single shared max_iter would mis-specify complexity systematically between arms that train on different row counts (weighted arms keep ~42% of rows after truncation). A systematic bias between the two things being compared is worse than 0.83% of measured random noise. Mitigations: pool bandwidth selection across folds, carry 0.83% in the uncertainty budget, seed-robustness check on final configurations. Known blemish to state in methods: early stopping uses a random 10% internal split of chronological data to pick the iteration count; it never touches validation or test data. | Agreed |
| D-035 | 2026-10-20 | PRE-REGISTERED PREDICTION, before any weighted model is fitted: the relative gain from similarity weighting will be LARGEST for the regularized linear family and SMALLEST for the tree families. | Local weighting is the standard route to nonlinearity for a linear model (the LOESS principle): fitting locally approximates a curve a global line cannot. Unweighted and tuned, ElasticNet reaches only +2.1% skill despite receiving site_season_clim as a feature, so its deficit is representational rather than informational, and weighting addresses exactly that deficit. Trees already represent nonlinearity globally, so weighting mainly costs them data. Reported whether or not it holds. | Registered |
### D-036 — Geographic bandwidth grid closed, selection deferred
The bandwidth grid stays at 20 / 50 / 125 / 300 km for the two tree families
and is NOT extended, although 300 km is an edge winner for both. Justification:
the ElasticNet curve was extended to 800 / 2000 / 3000 km and locates the
maximum between 125 and 300 km with monotone decay beyond; the kernel and site
geometry are identical across families; above ~212 km no truncation occurs, so
every extra tree fit uses a full fold and would cost about 8 h of compute to
refine an effect smaller than those learners' measured seed noise (0.83%).
This is a deliberate deviation from the standing convention of extending the
grid rather than accepting an edge winner, recorded as such. The CHOICE of
operating bandwidth is deferred to Stage 4, because the pooled optimum (300 km)
and the mainland optimum (125 km) differ and the choice interacts with the
open stratification question.

### D-037 — Weighting implementation verified by kernel decay rate
The originally specified check — that h = 300 km should reproduce the
unweighted fit — was mis-specified: at 300 km weights still span 1.0 down to
0.011 over the 636 km maximum separation, a 90x range. The correct test is
whether the deviation from the unweighted fit decays as 1/h^2, as a Gaussian
kernel requires. Observed over 800 -> 2000 -> 3000 km, the decay matches the
predicted 6.25x and 2.25x to within 3% on three independent quantities
(mean prediction difference, maximum prediction difference, MAE gain).
Accepted as verification.

### D-038 — D-029 refuted
The registered prediction that similarity weighting would help MORE at island
sites is refuted. The measured effect is the opposite in all three families at
every bandwidth. Reported as a refutation, with the predicted direction stated
alongside the observed one.

### D-039 — Sparsity explanation refuted; surviving explanation is a hypothesis
The proposed explanation for the island penalty — that a tight kernel leaves
isolated island targets with too few training neighbours — is also refuted.
Site-level Spearman correlation between neighbour count and harm is POSITIVE
(+0.413 at 125 km, p = 1.1e-45), because at wide truncation radii neighbour
count measures centrality within the Southern California Bight rather than
isolation; the Channel Islands are central, not peripheral. The surviving
explanation, that geographic distance proxies environmental similarity well
along a continuous coastline and poorly across the Bight, is labelled a
HYPOTHESIS and is tested directly by the environmental arm.

### D-040 — Per-island reporting rule
Island-level effect estimates with fewer than 300 evaluable rows are reported
as indicative only: Santa Barbara I. (92 rows) and Santa Catalina I. (122).
These are also the two where the linear and boosted families disagree in sign.
The aggregate "island" figure is never reported without the per-island
breakdown, because it averages San Nicolas (-48.9%) with Santa Barbara I.
(+24.4%) and describes no island.

### D-041 — Environmental descriptors: thermal regime only in the first pass
The environmental arm is built on three descriptors from MUR monthly SST
(jplMURSST41mday, 0.01 degree, degC): long-run mean temperature, seasonal
range, and interannual standard deviation. Wave exposure is deferred to an
extension if hours allow. Consequence for reporting: the arm is described as
THERMAL-REGIME similarity, not "environmental" similarity, until waves are
added. Monthly rather than daily SST is used because all three descriptors are
climatological and monthly data is about 30x smaller; daily data would only be
needed for extreme-event descriptors, which are deliberately not used.
Descriptors are computed on an expanding window ending before each fold's
validation year, never over the full record.
