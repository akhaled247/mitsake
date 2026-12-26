# M1442 preregistration — contrastive spatial proposal activation

## Hypothesis

M1400 showed that frozen M1373 spatial heads predict future own placements and intersect legal placements. M1401's raw sum of `self_win_square` probabilities ranked static-policy actions poorly. A more principled score is the per-square log likelihood ratio between the winning-conditioned and unconditional own-placement heads. This may identify a useful additional legal root while avoiding the base-rate bias of raw probability sums.

## Method

- Freeze M1373 candidate model `5b6e44851f1f50d03424999c85c7f9a26e39b9ca556edbf78d47998951143f31`. Use only the correctly timed previous own post-action features already defined by M1400/M1401. No retraining.
- Generate 120 fresh local M1122-policy games with seeds 14420001–14420120. No match seeds, outcomes, or hidden tile identities are read or serialized. One CPU worker; NWL23 remains local.
- Before the main run, use three disjoint smoke games 14429101–14429103 only to check activation, feature shapes, model loading and artifact writing. Smoke results do not enter the main cohort or thresholds.
- On each eligible next own play, enumerate legal placements. For each newly occupied square use `log(sigmoid(self_win_square_logit)) - log(sigmoid(self_square_logit))`; sum across the move's newly occupied squares. Select the legal move with greatest fixed score, stable generator order for ties.
- Compare against static-equity top six and the M1401 raw-sum head. Protect static rank one and the immediate-score best; the proposal is only considered as a replacement for static rank six. Report action change frequency, static equity difference from rank six, per-game aggregates and cluster bootstrap intervals. Do not persist board, rack, action, or tile data.

## Advancement screen

Advance to a separate terminal-value evaluation only if at least 5% of eligible roots produce a distinct proposal whose static equity is within 10 points of static rank six, and the cluster-bootstrap 95% lower bound for that activation rate is above zero. Otherwise close the proposal route. This is a preflight for candidate-support utility, not an action-quality or strength claim. No threshold changes after invocation, no engine integration/default change.

## Integrity

Freeze the script, frozen model, model source, local lexicon, native extension and relevant generator source before running. Do not rebuild native code. Preserve coworker-owned files and processes.
