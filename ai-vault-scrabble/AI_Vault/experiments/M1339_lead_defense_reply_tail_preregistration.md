# M1339 — leading-position reply-tail risk screen

## Hypothesis

Under sampled mean reply value, four independent rack draws can underweight an occasional decisive bingo reply. In a public lead of at least 20 with at least 21 tiles in the bag, a fixed lower-tail-sensitive root selector may choose a safer move and reduce poor reply outcomes. This tests a different objective from M1258's raw trial increase and M1259's common-world adaptive allocation.

## Development cohort

Use only public pre-decision views and recorded own actions from the independently audited, outcome-excluding M1315 rollout turn file. Do not open M1315 panel outcomes, opponent racks, or actual future bag contents. Eligible public state: a completed search decision, own rack size seven, bag count at least 21, and own score lead at least 20. Select one SHA-256-minimum eligible row per source seed cluster, then select the first 20 clusters by SHA-256 of `M1339-cluster:<seed>`. This reuses a historical public-state source used for other development; all rack assignments below use new namespaces and this can only screen a mechanism, not confirm strength.

## Arms

The control is the recorded rollout action. Candidate support is the existing six static-equity roots plus the recorded action, deduplicated, preserving the existing hard immediate-score floor relative to static equity rank one. Discovery uses 64 new public-consistent opponent-rack assignments per root. Select the feasible action maximizing `0.75 * mean(one-ply utility) + 0.25 * lower-tail-CVaR10(one-ply utility)`, where utility is existing root equity minus that rack's maximum legal reply score. The coefficient and tail level are fixed here; no tuning on these roots.

Evaluate control and selected candidate on 128 independent public-consistent rack assignments per root, common to both actions. Report structural zeros, action changes, per-root paired mean utility, lower-tail CVaR10, and the fraction of maximum replies scoring at least 50 (descriptive bingo-score proxy). Bootstrap the 20 source clusters 20,000 times with seed 13390101.

## Gate and limits

Advance only if at least 4/20 actions change, the candidate-minus-control held-out CVaR10 mean is positive with a 95% cluster-bootstrap lower bound above zero, and the held-out mean utility difference's lower confidence bound is greater than -1.0 point/root. Otherwise stop. This is a one-ply development screen, not terminal W/D/L or strength evidence. A pass authorizes a new outcome-blind public-root cohort and paired terminal continuation pilot; it cannot change defaults.
