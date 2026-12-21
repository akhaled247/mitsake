# M1148: high-leave roots omitted by the six-root equity pool

Status: registered before extracting per-decision root rankings. Retrospective opponent-panel diagnostic only.

## Question

Does Mitsake's fixed top-six static-equity root pool commonly exclude a legal, near-score move with substantially better KLV2 leave, and is that omission more common in losses than wins?

## Cohort

Use every replayable M1126 depth-2 Mitsake play decision from all 80 seat-swapped games. Include only public views with a seven-tile rack and bag >=7, where the recorded action is a generated legal move and at least six legal plays exist. Cohort selection uses trace actor/action, public view and bag only; outcome is joined after the eligible decisions are frozen. No opponent private rack is used.

## Root opportunity definition

Recompute the six roots selected by the existing KLV-backed static-equity ranking. For every legal move, compute KLV2 retained-leave value. A **near-score leave outsider** is any legal move outside the six-root pool with score no more than ten points below the sixth-ranked root and leave value at least **1.0 KLV points above** the highest leave among the six admitted roots. For each view retain the highest-leave qualifying outsider, if any. Verify the recorded action is legal and report whether it belongs to the six-root pool.

Report opportunity frequency, KLV gain, score gap, actual-action admission, phase and retrospective W/D/L. Compare loss vs win opportunity rates with a 40-seed-cluster bootstrap 95% interval (10,000 replicates, seed 1148). Do not use outcome strata to select positions.

## Advance rule

Only register a prospective root-admission utility screen if the outsider occurs in >=15% of eligible views and the loss-minus-win opportunity-rate difference is at least +5 percentage points with cluster-bootstrap lower bound >0. Otherwise close without implementation. A pass supports only a fresh outcome-blind public-world screen, not a strength claim or champion change.

## Integrity

Require exact M1126 trace and summary pairs; all recorded actions legal; local NWL23/KLV2 identity; record per-view results, source hashes and runtime. No matches, official seeds, production changes, or reuse of any closed result as a strength criterion.
