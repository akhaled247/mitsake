# EX043 M996 decision quality screen ? 2026-12-13

## Frozen actions and worlds

Two archived M996 baseline decisions and their local SearchAgent references were frozen before new hidden-world sampling in `EX043_m996_action_freeze_before_worlds_20261213.json`. Both action pairs were verified legal from the exact serialized public view and acting rack. For each position, 12 fresh synthetic worlds split the public unseen multiset into an opponent rack and ordered bag. Each paired world was reused for both root actions; game tile invariants and move application passed. World rack and bag orders are retained in `EX043_m996_synthetic_worlds_20261213.json`.

A common local SearchAgent continuation (6 candidates x 64 trials, depth-1 legacy) chose one opponent reply after each frozen root action. The paired outcome is Mitsake-seat spread immediately after that reply, not a completed game:

| Position | Reference minus archived mean spread | 95% paired t interval | Positive pairs |
| --- | ---: | ---: | ---: |
| Ordinary median-wall turn | +42.4 | [+33.8, +51.1] | 12/12 |
| Suspicious negative interval | +51.7 | [+47.2, +56.1] | 12/12 |

These are conditional on one reply from the same Mitsake continuation model. The reference actions were selected before these worlds, so this is honest out-of-sample exposure to new hidden worlds, but the two positions themselves were selected from M996 diagnostics and this is not independent position validation. No full-game rollout, score-rate, W-D-L, or strength claim is available.

## Localized profile and limit

On the M996 frozen source/worktree, 4-trial and 64-trial root searches chose the same reference move on both fixtures. Each reference move was equity rank 1 and appeared in the six-root list. Uncapped local wall ranged 0.52?3.26 s; these exploratory timings are not a fair-clock comparison. More trials did not change these two choices, so the screen does not support a trial-count intervention.

The archived move is absent from the six-root shortlist when the archived public view is replayed through the frozen-source candidate generator. The archive did not capture historical root-candidate traces, so historical admission/ranking is **unverified**; the mismatch prevents attributing the archived choices to a particular ranking or rollout defect. Do not infer that the archived engine failed to consider them solely from the reconstruction.

Decision traces, paired per-world outcomes, and scores are in `EX043_m996_matched_world_decision_eval_20261213.jsonl`; summaries in `EX043_m996_matched_world_decision_eval_summary_20261213.json`; shortlist check in `EX043_m996_root_shortlist_rank_20261213.json`; 4-vs-64 profile in `EX043_m996_frozen_source_trial_profile_20261213.json`. The seedless clock stop and M1038 hold are unchanged. No engine source was modified. The next useful development step is to capture actual root shortlist/rank/selected-candidate traces on fresh complete games, then test a candidate admission or allocation change on distinct positions under an actual decision cap.
