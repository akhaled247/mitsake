# M1211 Pareto score/leave/exposure root admission screen

**Route: frozen-position one-reply diagnostic only; no games or official seeds.** M1198's score-only top-3 equity + top-3 score admission changed 0/10 actions and had zero held-out utility difference. M643's richer Pareto selector over score, KLV2 leave, and open triple-word exposure was never adjudicated because its all-action oracle exceeded the compute budget. M1211 tests the existing Pareto selector against the six-equity-root control under equal-or-fewer root counts.

## Frozen cohort and arms

Use one first qualifying legal Mitsake `decision_start` view with bag >45 from `M1126_control_cluster11_game0.trace.jsonl` through `cluster20_game0.trace.jsonl`: ten disjoint M1126 clusters not used by M1197 (21–30) or M1198 (31–40). Select the first chronological view per cluster with `bag_count >45` and at least one legal play. Do not read summary results, scores, spread, winner, Quackle's private view, or later game state. Hash each full input trace and canonical selected public view.

Control: six roots from `candidate_pool="equity"`, four depth-one trials. Treatment: `candidate_pool="pareto_score_leave_exposure"`, three discovery roots, four depth-one trials. The treatment pool must contain no more than six unique legal roots. Both arms use the same search seed per view. Choose each arm's action from its four common search worlds. Evaluate the two selected actions on 128 fresh, shared uniform opponent racks per view, sampled from that view's combined unseen multiset with a separate fixed holdout seed. Utility is `our move score - opponent maximum immediate score + KLV2 leave`, using the same exact reply evaluator in both arms.

## Measures and decision

Primary diagnostic is treatment-minus-control mean held-out utility, paired within view, with a 20,000-replicate cluster bootstrap (one view per seed cluster; seed `12111001`). Also report action changes, pool sizes, overlap, selection/holdout wall, legality, source and asset hashes. Retain the opt-in candidate for further evaluation only if it changes >=3/10 actions, mean utility improves by >=1.0 point/view, the 95% cluster-bootstrap lower bound is >0, both actions are legal, and treatment root count never exceeds control. This is not a strength claim or champion/default gate. No criterion may change after results.
