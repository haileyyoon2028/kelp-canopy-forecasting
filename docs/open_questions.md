# Open questions (as of 2026-11-06)

Resolve by evidence, not assumption. Move each to the decision log once settled.

## Blocking Stage 1 (data audit)
- Q-001 Does the canopy product distinguish *Macrocystis pyrifera* from *Nereocystis luetkeana*? If not, what external source can establish giant-kelp dominance per site, especially near Monterey?
- Q-002 What exactly does the canopy variable measure, in what units, and over what spatial unit?
- Q-003 How does the product encode missing vs. observed-zero canopy? (Missing must never become zero.)
- Q-004 What is the real temporal coverage and aggregation — are "quarters" the product's own aggregation or ours to construct?
- Q-005 Which SST and wave sources are reachable anonymously, at what resolution, and what work is needed to align them to the canopy sites?
- Q-006 Are missing observations seasonally patterned (e.g. more winter cloud)? This would bias any seasonal summary.

## Blocking Stage 2 (protocol freeze)
- Q-007 Do the provisional split boundaries (1987–2009 development / 2010–2013 calibration / 2014–2019 test) survive the audit, or do coverage gaps force different ones?
- Q-008 What is the forecast issue date, and what is genuinely observable at that moment?
- Q-009 Primary error metric, aggregation across sites and quarters, and what improvement size counts as practically meaningful.

## Blocking Stage 4 (weighting)
- Q-010 Is target-specific weighting (a separate fit per forecast-receiving site) computationally feasible at full scale? Must be answered by measured runtime in a pilot, not estimated.
- Q-011 How do we detect weights concentrating on too few sites, and what do we do when they do?

### OPEN — stratum-specific configuration (must be settled before the frozen test)
Is the final system allowed to apply geographic weighting on the mainland and
not at the islands? Selecting this on development data is legitimate, but only
if declared in advance of touching 2014-2019. Related: the pooled bandwidth
optimum is 300 km while the mainland optimum is 125 km, so the bandwidth and
the stratification decision cannot be made independently.

### OPEN — design documents not yet in the repository
docs/data_sources.md (Stage 1a source audit) was drafted but never written to
disk. docs/weighting_design.md and docs/metrics_protocol.md may be in the same
state. Each exists as drafted content outside the repository and must be saved
in before submission; the provenance trail is incomplete without them.

## Q — Why is the weighting benefit near zero in the Santa Barbara Channel? (open, 7 Nov 2026)
Non-cumulative latitude bands on the sealed test (ElasticNet cmb125, mainland):
32.4-34.0 N +5.98%, 34.0-35.0 N **+0.58%**, 35.0-36.0 N +9.23%, 36.0-36.8 N +11.48%.
Not a north-south gradient, and not explained by canopy amount - the band with the least
kelp (mean cover 0.00837) gains +5.98% while a mid-range band (0.02570) gains +0.58%.

Untested speculation: the 34-35 N band is the mainland shore of the Santa Barbara
Channel, opposite the Channel Islands, so a 125 km neighbourhood pulls in many island
sites that behave differently - close in space, unlike in dynamics. Checkable by
computing each mainland site's island share of weighted neighbours and correlating with
its benefit. NOT attempted; the band figures are unbootstrapped (4,500-6,600 rows each)
and should be read as indicative. Found while running a planned test, so exploratory.

- Why is similarity weighting strongest at 36.0-36.8 N, the northern end of the
  mainland range? Consistent across all three model families, so not a quirk of one
  learner. Untested. Note this is also the band where bull kelp is most plausibly
  present; removing sites above 36.3 N moves the mainland result from +7.15% to
  +5.91%, so the effect is not an artefact of those sites, but the two facts are
  worth holding together.

- CLOSED, not supported: that the 34.0-35.0 N mainland band is weak because a 125 km
  neighbourhood pulls in Santa Barbara Channel island sites. Does not replicate
  across model families (see D-060).

- UNVERIFIED, recorded rather than glossed: the published checksum for
  knb-lter-sbc.74 revision 35 could not be retrieved programmatically. EDI's
  PASTA API refuses anonymous readMetadata and listDataEntities ("Public
  Access ... is not authorized"), and PASTA's own integrity checksums are SHA-1
  rather than MD5 in any case. What IS established: the download completed and
  the local file is 2,445,057,209 bytes, matching the published size, with local
  MD5 70a7cb9e36d475e8673cf8bbee5f671c. Provenance therefore rests on file size
  and a successful read of 593,427 stations x 171 quarters, not on a checksum
  match.
