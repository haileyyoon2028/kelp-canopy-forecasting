# Open questions (as of 2026-10-19)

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
