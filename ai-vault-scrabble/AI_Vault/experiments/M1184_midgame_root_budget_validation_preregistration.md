# M1184: midgame root-budget validation

**Status: preregistered frozen-position diagnostic.** M1183's all-phase effect floor failed, while its midgame-only heldout estimate was +1.410 points/view. M1184 tests this narrower hypothesis on untouched M1126 decision clusters 11-20. It is not a strength, keep/revert, or champion-adoption result.

## Cohort

Read only `M1126_control_cluster11_game0.trace.jsonl` through `cluster20_game0.trace.jsonl`. From `decision_start` events with `engine == "Mitsake"`, use the earliest trace-order midgame (`bag_count` 16..45) public view with at least one legal play under the local NWL23 lexicon. Selection may inspect only the public view and legal move generation. Require one view from each of the ten clusters, without replacements.

## Comparison and heldout scoring

Use current local source/native and `SearchAgent` with six equity roots, depth one, max-score reply, legacy utility, exact-endgame settings as in M1183. Compare 4 trials against 32 trials, setting `pair_trial_samples=True` in both arms with the same deterministic position seed. Verify nested rack samples. Score both chosen legal plays on 128 separate, identically sampled opponent racks per position, with an independent RNG domain, using `score - opponent max legal score + KLV2 leave`. Persist each position as completed and record input, engine, native, lexicon, and KLV2 hashes.

## Gate

Primary is the mean treatment-minus-control heldout utility per view over ten seed clusters, with a two-sided 95% percentile cluster-bootstrap interval (20,000 resamples; RNG seed `11840001`). Advance only if mean gain is at least **+1.0 point/view** and the CI lower bound is **>0**. Report all ten positions, action changes, and wall time. A pass only supports a prospective fair-clock strength route; no default change or strength claim follows.

No games, opponent calls, official seeds, outcome fields, private rack state, or results-based subsets. Runner: `mitsake/scripts/m1184_midgame_root_budget_validation.py`.
