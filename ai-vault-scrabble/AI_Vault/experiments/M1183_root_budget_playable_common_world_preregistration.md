# M1183: playable common-world root-budget screen

**Status: preregistered, frozen-position diagnostic.** M1181 exposed substantial early root-choice sensitivity but did not isolate trials because default samples were candidate-sequential. M1182 implemented common worlds correctly but stopped on a forced exchange outside its play scorer. M1183 uses a new block of public M1126 positions, explicitly selects playable views, and tests whether 32-trial root choices improve an independent one-reply utility estimate. This is not a full-game strength or champion-adoption test.

## Cohort and legal preflight

Read only `M1126_control_cluster21_game0.trace.jsonl` through `cluster40_game0.trace.jsonl`. Use only `decision_start` rows with `engine == "Mitsake"` and public `view`. Do not inspect actions, outcomes, private racks, or later trace rows for selection. In each cluster, select the earliest trace-order view in bag phase `>45` and the earliest in `16..45` that has at least one legal play under the local NWL23 lexicon. Legality is computed only from that public board and acting rack. Require 40 views (20 clusters x 2 phases), or stop without replacement. This is disjoint from M1181/M1182 position rows; the M1126 corpus has prior unrelated analyses, so no claim of a never-before-seen corpus is made.

## Root choice and independent evaluation

On the current local source/native, compare `SearchAgent` with six equity roots, depth one, max-score opponent reply, legacy utility, and the registered exact-endgame settings. Control uses four trials; treatment uses 32. Set `pair_trial_samples=True` in both arms and the same deterministic position seed. Verify that the treatment's first four sampled racks exactly equal the control's four racks. This isolates budget under common root worlds and differs from the shipped M1099 sampling coupling; do not call it an exact champion replay.

For each selected play, independently sample **128** opponent racks uniformly from the public unseen multiset with a separate RNG domain. On each identical holdout rack, evaluate both actions as `score - opponent max legal score + KLV2 leave`; enforce legal rack counts. Record per-world paired deltas, position means, source/native/lexicon/KLV2 hashes, and durable progress after every completed view. Any non-play action, illegal placement, invalid rack sample, or missing KLV2 is an integrity stop.

## Analysis and gates

Primary is treatment-minus-control held-out utility, first averaged within each of 20 seed clusters. Use a two-sided 95% percentile cluster-bootstrap interval over 20 clusters, 20,000 resamples, RNG seed `11830001`. Report phase means, action-change count, full decision wall, and every position result. Advance only if the overall mean is at least **+1.0 point per view**, the CI lower bound is **>0**, and neither phase mean is negative. A pass supports only designing a prospective fair-clock match; it cannot change a default or claim stronger play.

No matches, opponent calls, official seeds, result-based subsets, or champion changes. M1126 outcomes and private fields are excluded from inputs and selection.

Runner: `mitsake/scripts/m1183_root_budget_playable_common_world_diagnostic.py`.
