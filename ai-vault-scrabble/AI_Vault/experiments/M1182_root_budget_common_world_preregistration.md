# M1182: common-world root-budget screen

**Status: preregistered, frozen-position diagnostic.** M1181 was integrity-limited because default candidate-sequential sampling did not nest all candidates across budgets. M1182 tests whether a 4-to-32 trial increase changes and improves root choices under explicit common random worlds. This is not a full-game strength, keep/revert, or champion-adoption test.

## Cohort

Use only `M1126_control_cluster01_game0.trace.jsonl` through `cluster20_game0.trace.jsonl`. Read `decision_start` events where `engine == "Mitsake"` and use only their public `view` object. Do not inspect actions, outcomes, private racks, or later trace events for selection. Per cluster, select the earliest view with bag count `>45` and earliest with bag count `16..45`, ordered by trace order. Require 40 positions (20 clusters x 2 phases); otherwise stop without replacement. This cohort is disjoint from the M1099 views used by M1181 and uses the public state only.

## Root choice comparison

Run current source/native with otherwise fixed `SearchAgent(candidates=6, rollout_depth=1, exact_endgame=True, exact_endgame_tile_threshold=6, reply_eval=max_score, rollout_utility=legacy, candidate_pool=equity, reject_score_sacrifice_override=True)`. Control uses four trials; treatment uses 32. Set `pair_trial_samples=True` in both arms so candidate values use common sampled opponent racks, and use the same deterministic diagnostic seed for each position pair. This explicitly changes only the sampling coupling relative to M1099's default; report it as a budget-isolation diagnostic, not as an exact replay of champion decisions. Warm the trie on a separate discarded call.

## Independent action scoring

For each selected action, draw **128** opponent racks from the same public unseen multiset using a position-specific holdout RNG seed independent of both search arms. Score both actions on these identical held-out racks using the exact frozen depth-1 utility `move score - opponent max legal score + KLV2 leave`, with WESPA double-out untouched and no opponent face inference. Save the per-world paired differences and their mean for every position. Fail closed if either action is not legal from the view, a sample violates tile counts, or any scoring call is incomplete.

## Analysis and gates

Primary is treatment-minus-control held-out utility per position, averaged first within seed cluster; compute a two-sided 95% percentile cluster-bootstrap interval over 20 clusters with 20,000 resamples and RNG seed `11820001`. Report early and mid means, action-change count, per-arm wall, and all position-level results. Advance only if overall mean is at least **+1.0 point per view**, bootstrap lower bound is **>0**, and neither phase mean is negative. Otherwise close with no advance. This gate supports only a fresh design for a prospective fair-clock match; it cannot authorize a default change.

No games, opponent processes, official seeds, results-based subsets, or champion changes are allowed. Persist one progress row per completed position. Preregistration must be saved and hashed before execution.
