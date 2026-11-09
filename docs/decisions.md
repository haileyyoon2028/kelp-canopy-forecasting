# Decision log — quarterly giant kelp canopy forecasting

Append new rows as decisions are made. Never delete a row; mark it Superseded and
add the replacement, so the reasoning trail stays intact.

| ID | Date | Decision | Reason | Status |
|----|------|----------|--------|--------|
| D-001 | 2026-11-06 | Research question: can similarity-weighted training (geographic, environmental, combined) forecast next-quarter giant kelp canopy more accurately than unweighted training? 3 model families x 4 training approaches = 12 configurations, plus 3 naive benchmarks. | Supersedes earlier alternative framings. Weighting, not fixed grouping, is the comparison. | Agreed |
| D-002 | 2026-11-06 | Study region: mainland California coast, Monterey Peninsula (~36.6 N) to the California–Mexico border (~32.5 N). Offshore islands excluded. | Giant-kelp-dominated mainland coast. Spans Point Conception, so geographic and environmental similarity genuinely disagree, which the hypothesis needs. | Agreed, provisional on audit |
| D-003 | 2026-11-06 | Final site eligibility decided by species information and canopy/environmental coverage, not fixed in advance. | Satellite canopy may not separate giant from bull kelp; dominance must be established, not assumed. | Agreed |
| D-004 | 2026-11-06 | Species ambiguity handled by sensitivity analysis: repeat the comparison excluding possible-mixed-species northern sites and report whether conclusions change. External species screening attempted first if cheaply reachable. | Preserves the environmental contrast while documenting that results do not hinge on a contested boundary. | Provisional — confirm after audit |
| D-005 | 2026-11-06 | Data access assumes anonymous public sources. A free personal account is acceptable if a specific source requires one. | Reproducibility by third parties. | Agreed |
| D-006 | 2026-11-06 | macOS with Anaconda. No packages installed until the audit establishes which file formats we must read. | Speculative installs break conda environments. | Agreed |
| D-007 | 2026-11-06 | Raw data in data/raw is never edited or overwritten. All processed files must be reproducible from raw plus code. | Preserves the audit trail. | Agreed |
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

### D-042 outcome — thermal similarity, mainland clause upheld, island clause refuted
Mainland optima agree across arms to 0.07, 0.59 and 0.22 percentage points for
the three families, confirming the prediction that the two kernels would differ
little there (rank correlation between the distance measures was +0.925 on the
mainland, measured before the arm ran). The island clause fails: thermal
weighting does not beat geographic weighting at the islands in any family, and is
worse for the forest and the boosted model.

### D-043 outcome — combined kernel adds nothing, as predicted
Differences from the better single arm across the nine family-stratum cells:
+0.17, +0.30, +0.17, +0.19, -0.31, +0.30, -0.01, -1.05, -0.33 pp. Eight of nine
under 0.35 pp. The "optimum shifts wider" half held in only 3 of 9 cells and is
recorded as partially confirmed.

### D-044 — frozen test design, declared before any test data was touched
PRIMARY: each family's pooled-best weighted configuration against unweighted,
pooled over all test sites. SECONDARY, declared in advance: a stratum-specific
system taking mainland rows from the weighted leg and island rows from
unweighted, assembled from the primary's own predictions at no extra compute.
Binding reporting rule: the pooled number is the headline; the stratified number
is always labelled and always accompanied by the fact that the stratification was
chosen on development data.

### D-045 — site universe held fixed at 1,088 for the frozen test
Not widened to whatever qualifies over 2002-2019. Letting the site set change at
the same time as the period would confound period with universe. 16 of the 1,104
eligible sites have no complete-case development rows and remain documented
attrition in both windows; one further site has no complete-case test rows, so
the test evaluates 1,087.

### D-046 — CDIP wave model excluded by a pre-declared gate
The gate was written before the catalogue was inspected: if the Channel Islands
have no alongshore transects, CDIP must not be used, because the islands were
the only reason to want it. The catalogue lists fifteen mainland counties
(D, OC, L, VE, B, SL, MO, SC, SM, SF, MA, SN, M, HU, DN) and no island. Gate
fired. A fetch index computed from the SST land mask remains as a screening
test, not a fourth arm.

### D-047 — calibration-years run declared before the test was analysed
The 2010-2013 run on the same five configurations was specified and launched
BEFORE any frozen-test number was computed, to disambiguate "the method does not
work" from "the heatwave breaks any method". The ordering is what makes it a
replication rather than a second attempt. Outcome: the island penalty replicates
pre-heatwave (-5.79%) and the mainland gain replicates (+4.83%).

### D-048 — deployment recommendation separated from the hypothesis result
The deployable model is gradient boosting, UNWEIGHTED. Chosen on absolute
accuracy: at 0.019133 test MAE it is 54% better than the weighted linear model
that carries the +6.05% headline. Weighting is not recommended for it because
the benefit reversed sign between out-of-sample windows (+1.05% test, -0.68%
calibration) and the test gain sits inside the family's 0.83% seed noise. The
research answer and the engineering answer are different, and both are reported.

### D-049 — thermal descriptor set final at two dimensions
sst_mean and sst_damping (the residual of seasonal range on mean). Raw seasonal
range is excluded because it correlates with mean SST at r = 0.980, and the
product kernel would then contain the same factor twice. sst_iav_sd is excluded
on a stability measurement: from the first development fold to the last, each
site's value changes by a median of 137% of the between-site spread. The
stability check was planned but its threshold was not pre-declared; logged
honestly.

### D-050 — two claims corrected after the fuller test analysis
Two statements made from the primary-configuration table alone were wrong and
are corrected in the record: (1) that no configuration clears the 5% threshold
on test - the pre-declared mainland leg reaches +6.05%; (2) that two registered
predictions failed - the island penalty replicated in 2010-2013, and D-035's
family ordering holds when each family is taken at its own best configuration.
Cause: concluding from a partial table before the per-configuration and
pre-heatwave analyses existed.

D-051. Validation folds for the revision-35 development window are 2008–2013 (six), not the four years 2010–2013 declared when the windows were set. Reason: Landsat 5 ceased imaging in November 2011 and Landsat 8 launched in February 2013, leaving calendar 2012 covered by Landsat 7 alone with its scan-line corrector failed; 2012 is 69.9% observed and 46.7% complete-case, and 2013 inherits the gap through its lag features to the same 46.7%. Under four folds, 37.4% of the evidence selecting every bandwidth would come from those two years, whose surviving rows favour better-observed sites. Six folds reduce that share to 23.5% and raise validation rows from 11,958 to 19,021, at an estimated 109 h of background compute against 81 h. The change is confined to the development window and so leaks nothing from calibration or test. Declared 28 Oct 2026, before any arm was run.

D-052. Site-to-SST-cell linking uses a planar metric with ky = 110.574 km per degree latitude and kx = 111.320·cos(34.5°) km per degree longitude, recovered from the revision-16 link file by least squares (implied reference latitude 34.5011°, residual max 0.21 m). The remaining sub-metre discrepancy is consistent with the original having used the NetCDF's float32 coordinates rather than float64; it is not pursued further. The rebuild adopts this metric for both grids so the geometry is identical to revision 16. One site (S1097, displacement 0.777 km) is matched to a different cell under haversine, with monthly differences up to 0.03 °C — immaterial to descriptors that are multi-year means.

D-054. The geographic bandwidth grid stays closed at 20/50/125/300 km on revision 35. ElasticNet has an interior maximum (50–125 km plateau, with both 20 km and 300 km clearly worse), locating the kernel's optimum near 125 km. Both tree families instead improve monotonically toward the widest bandwidth, so their edge "winner" is the configuration closest to unweighted rather than an optimum, and the quantity an extension would refine (+0.76% for random forest) is smaller than the 0.83% seed noise measured for the boosted family. Same outcome as D-036, on stronger evidence.

D-055. Compute jobs are run strictly one at a time, plugged in, lid open, launched with caffeinate -dimsu. Measured: the thermal ElasticNet leg run alongside the geographic tree job took 42.7 s per target fit against 0.03–0.58 s on an idle machine, while the tree job showed no slowdown at all.

D-057. Random forest's secondary (mainland) configuration is set to cmb300, the same as its primary, rather than env100. On development the two differ on the mainland by 0.10 percentage points (+1.50 against +1.40) — inside the noise of this study. Carrying both would add roughly 28 h to the test and 18 h to calibration for a distinction we could not defend. Evaluated configurations are therefore: ElasticNet env100 and cmb125; random forest cmb300; HistGBM bw300; plus unweighted for every family. Declared 3 Nov 2026, before any 2014–2019 or 2020–2026 result exists.

D-058. No wave-exposure arm. The pre-declared screen required the fetch index to vary within an island and to track island forecast error; neither holds. Within-island variation is zero at three islands (sd exactly 0.00) because the MUR land mask does not resolve the Channel Islands — 529 of 529 island sites have no land cell within 5.5 km against 0 of 669 mainland sites. The apparent island fetch~MAE correlation of +0.149 is a canopy-amount confound: fetch~mean_y is +0.139 on the same sites and fetch~rel_mae is −0.013 (p = 0.78). Combined with D-046, which excluded CDIP because its catalogue has no island transects, wave exposure is reported as a documented limitation with measurements behind it rather than as untested speculation. Declared 6 Nov 2026.

## D-053 — Thermal descriptor definition (30 Oct 2026)
For validation year Y, use complete calendar years **2003 through Y-1**; the partial 2002
(June onward) is excluded. `sst_mean` is the mean of every monthly value in that window;
`seas_range` is max minus min of the twelve-month climatology; `sst_damping` is the
residual of `seas_range` regressed on `sst_mean` across sites by ordinary least squares.
Recovered by reproducing the stored revision-16 descriptor file exactly (15,456 rows,
max difference 3.55e-15 and 9.97e-17). The diagnostic that identified it: the signed gap
from the all-months variant is largest at valid_year 2006 (-0.063 degC) and decays
monotonically to zero by 2018, exactly as excluding seven summer-weighted months predicts.


## D-056 — Environment discipline for background runs (31 Oct 2026)
All background jobs are launched from a shell with `kelp` active and from the project
root. The thermal arm's first two blocks were produced under Anaconda base (different
scikit-learn and pandas) and were quarantined to data/interim/r35/quarantine_base_env/
rather than reused. The geographic arm was verified unaffected: rebuilding
pred__enet__bw125__2008.csv under `kelp` reproduced the stored file with a maximum
difference of exactly 0.

## D-059 — D-004's species sensitivity analysis, discharged (7 Nov 2026)
The Landsat classifier has a single kelp class and does not separate *Macrocystis*
(giant kelp) from *Nereocystis* (bull kelp). The justification for the region is the
data producers' own boundary: the EDI biomass layer runs from near Ano Nuevo (~37.1 N)
south, "representing the range where giant kelp is the dominant canopy forming species",
and the whole study region lies south of it. This is regional dominance, not per-pixel
identification.

D-004 required repeating the comparison with northern sites excluded. Re-scoring the
sealed test (ElasticNet cmb125, mainland):

| cut | mainland sites | effect |
|-----|----------------|--------|
| <= 36.8 (all) | 655 | +7.15% (reproduces exactly; filter check) |
| <= 36.3       | 577 | +5.91% |
| <= 36.0       | 512 | +5.75% |
| <= 35.5       | 403 | +2.99% |

Bull kelp's plausible contribution is at the Monterey end (36.3-36.8 N). Removing that
band leaves +5.91%, above the pre-declared 5% threshold. **Species ambiguity does not
undermine the result.** Standing phrasing for the write-up: "kelp canopy, which in this
region is dominated by giant kelp; the satellite does not distinguish species."


## D-060 - Post-hoc latitude bands: bootstrapped, reported, never headline

The four non-cumulative mainland latitude bands were chosen AFTER the sealed test was
opened and were not in the registered plan. They were bootstrapped with the identical
ratio estimator, seed (20261106) and B (4,000) as the headline result, mainland only,
and the four bands were asserted to partition all 655 mainland sites.

Outcome. The ElasticNet weak band at 34.0-35.0 N does NOT replicate across families:
random forest's flat band is 35.0-36.0 N and HistGBM is flat in three bands of four.
Three families with three different weak spots is noise, so the earlier speculation
that a 125 km neighbourhood pulls Santa Barbara Channel sites toward the islands is
recorded as NOT SUPPORTED, not as a finding.

What holds: 36.0-36.8 N is positive for all three families under both resampling
schemes (enet +11.48 [+8.37,+14.56] site / [+7.10,+15.74] quarter; rf +5.11
[+3.78,+6.65] / [+3.45,+7.10]; hgb +4.38 [+2.35,+6.40] / [+2.39,+6.59]) and is the
only band for which that is true.

Binding: the figure's caption opens with the word EXPLORATORY, and this result may not
be used as a headline claim. Adding intervals to a post-hoc analysis does not make it
pre-registered. Table: outputs/tables/r35/latitude_band_bootstrap_r35.csv.


## D-061 - Two post-hoc analyses before the write-up: importance and site characteristics

Both were run at the user's request after the sealed test was opened. Both are
EXPLORATORY and captioned as such in figure 7 (importance_and_site_size_r35.png).

(a) GROUPED PERMUTATION IMPORTANCE. Measured out-of-sample: the deployed
specification was refit on 2002-2019 only and shuffled on the 28,257 sealed-test
rows (base MAE 0.015498, 20 shuffles, seed 20261108). The deployed model itself
could not be used because it trains through 2026 and the measurement would have
been in-sample. Correlated predictors are shuffled as groups with one shared index,
so within-block structure survives and only the link to the target is broken.

Result: recent history +66.9%, site climatology +52.9%, season +8.1%, location
+2.8%, data quality +0.6%, dormancy +0.4%, site size +0.03%. Individually the
strongest predictor is site_season_clim at +44.7%, 3.4x lag1 at +13.2%. The model
is climatology-anchored, not persistence-following, which is the mechanism behind
the turning-point limitation rather than a separate finding.

BINDING INTERPRETATION: the model already has lat, lon and is_island as predictors
and permuting all three costs 2.8% of its error, while similarity weighting of the
TRAINING SET buys 5-7% on the mainland. Weighting does not supply location
information; it changes which observations are learned from. This is the answer to
"why not just add latitude and longitude as features".

(b) SKILL VERSUS SITE CHARACTERISTICS. The pre-declared gate (|rho| >= 0.10 against
rel_mae and p < 0.05/12) was found INVALID on first run: mean cover sits in the
denominator of rel_mae, so the mean-cover cross-check written into the rule cannot
detect that confound. Corrected to partial Spearman with mean cover, and separately
mean cover plus latitude, removed from both variables by rank regression. Raw and
partial values are both reported in
outputs/tables/r35/skill_vs_site_characteristics_r35.csv.

Result: ONE finding of four candidates. Habitat size is related to relative error at
rho -0.191 pooled, -0.193 mainland, -0.194 island (all p <= 0.001) after removing
cover and latitude, and does not move under any control. Mean SST is null once
latitude is held fixed (+0.043, p 0.26). Seasonal range has opposite signs on the
mainland (-0.167) and islands (+0.172) and is not interpretable. Thermal damping
changes sign with the control set and is not reportable.

LIMITATION, measured not assumed: rho(latitude, mean SST) = -0.944 and
rho(mean SST, seasonal range) = +0.962. On a north-south coastline these are one
variable. This design cannot separate "warm sites forecast worse" from "southern
sites forecast worse", and no thermal claim may be made from it.

Caveat on the surviving finding: a larger reef averages over more Landsat pixels in
the OBSERVATION as well as the forecast, so part of the relationship is measurement
smoothing rather than ecology. Median absolute error RISES with reef size
(0.0163 -> 0.0204 across quartiles) while median relative error FALLS
(0.758 -> 0.646); any statement must name which metric it uses.


## D-062 - Placebo kernel: the gain is similarity, not shrinkage

Gap identified in a pre-write-up review: nothing in the project distinguished
"weighting helps because nearby and thermally similar forests are informative"
from "down-weighting most of the training data acts like regularisation". A
sceptic could have attributed the whole result to the second mechanism.

Design. src/run_placebo_arm_r35.py is derived from run_combined_arm_r35.py by
named substitution, with probe asserts confirming the kernel expression, the
truncation rule, the bandwidths and the learner call are untouched. One random
bijection over sites per seed relabels BOTH distance matrices, Dg[ix_(p,p)] and
Dz[ix_(p,p)], fixed across folds and SHARED between the geographic and thermal
legs so their real correlation (rho -0.944 between latitude and mean SST) is
preserved. Five seeds, six folds, ElasticNet cmb125, development window only.
The sealed test was not touched.

Pre-declared reading, fixed before the run: mechanism SUPPORTED if the largest
placebo mainland value is below +2.0%; REFUTED if the mean exceeds +3.0%;
otherwise INCONCLUSIVE.

Result. Real cmb125 mainland +5.12%. Placebo mainland +0.01, -0.24, +0.09,
+0.24, -0.08 across the five seeds: mean +0.00%, sd 0.18. Pooled across all
sites every placebo seed is slightly NEGATIVE (-0.02 to -0.38%), which is what
added variance without added information looks like. Verdict: SUPPORTED.

Fairness check. Real keeps a median 23,279 rows with median ESS 239 sites;
placebo keeps 23,195 rows with ESS 244. Same data volume, same weight
concentration.

Falsification check, pre-committed because an exactly-zero result is suspicious.
The placebo is not collapsing to the unweighted fit: it changes 92.7-93.0% of
predictions, mean |difference| 0.00289 and max 0.12, against the real kernel's
0.01184. It moves the model a quarter as far as the real kernel and gains
nothing.

BINDING SCOPE: the mechanism claim is established for ElasticNet cmb125 on the
mainland in the development window. It was NOT run for the tree families or on
the sealed test. Extending it to those is inference, and must be labelled as
such. Table: outputs/tables/r35/placebo_kernel_r35.csv.

Registered prediction LOST: the agent expected the placebo to land at +0.5 to
+1.5% because shrinkage should regularise. It landed at 0.00%. ElasticNet at
alpha 1e-3 is nearly unregularised and 19 parameters fitted to an effective 244
sites was never short of data.


## D-063 - Forecast horizon stays at one quarter; skill decay measured separately

Question raised before the write-up: is a one-quarter horizon too short to be
interesting? Three options were weighed. Extending the horizon does not test the
similarity-weighting hypothesis, so evaluating new horizons on the sealed window
would have spent the "opened exactly once" property for no gain to the central
claim. DECIDED: the submission's horizon stays at one quarter, and the question
is answered by measuring skill decay on the CALIBRATION window only.

Method. No feature rebuild was needed. The existing feature row for quarter q
uses only data up to q-1, so its forecast origin is q-1; predicting h quarters
ahead from that origin means attaching the target y at quarter q+h-1. Every
predictor was therefore already known at the origin by construction and no
horizon sees future data. The `quarter` predictor is replaced by the TARGET
quarter-of-year, which is known in advance and leaks nothing; at h=1 the two are
identical, which is the verification gate (asserted: target_qi == qi, quarter
unchanged, target identical to the original y). Train on target_year <= 2013,
evaluate 2014-2019, HistGBM unweighted, no similarity weighting.

The climatology benchmark is valid unchanged at every h <= 4: prior same-season
observations sit at target-4, target-8, ..., all at or before the origin. The
benchmark therefore does not degrade with horizon while the model does.

KNOWN CONSERVATIVE BIAS, accepted deliberately: site_season_clim and clim_dev
remain aligned to the ORIGIN's season rather than the target's, so skill at
h > 1 is UNDERSTATED. The curve is a lower bound. Realigning the climatology to
the target season under an origin cutoff is the expensive version and was judged
worth doing only if the curve showed a cliff. It did not.

Result (MAE model / persistence / climatology, reduction vs climatology):
  h=1  0.019669 / 0.038898 / 0.035040  +43.9%
  h=2  0.026360 / 0.053291 / 0.035495  +25.7%
  h=3  0.027709 / 0.047445 / 0.036757  +24.6%
  h=4  0.026708 / 0.036235 / 0.036772  +27.4%

The model beats the site-season average at every horizon out to a full year.
Skill falls almost entirely in the FIRST step away from having last quarter in
hand, then holds flat. Persistence is WORST at h=2, half a seasonal cycle away,
and recovers by h=4.

BINDING: these are calibration-window numbers and must always be labelled as
such. They may never be quoted as sealed-test performance. Evaluation sets
shrink from 24,399 to 23,348 rows with horizon, so percentages are comparable
across horizons and raw errors are not; mean cover varies only from 0.0302 to
0.0314, with the two longer horizons slightly harder rather than easier.

Registered prediction WON: the agent predicted before running that the model
would beat climatology at every horizon with the margin falling from about 50%
to the 10-25% range, and that h=4 would beat h=3 because the target season
realigns with the origin season. Both held (+43.9% to +27.4%; h=4 MAE 0.026708
below h=3 at 0.027709). Table: outputs/tables/r35/horizon_skill_r35.csv.
