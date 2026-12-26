# M1296 results: on-policy counterfactual label feasibility

**Disposition: PILOT PASSED ITS DATASET-FEASIBILITY GATE; NO STRENGTH CLAIM.** Eight fresh public views were collected from current SearchAgent self-play trajectories, each in bag range 20-40, at the first move where the current chosen legal play differed from the legal maximum-score play. The view and action pair were frozen without outcomes or hidden racks.

Each view used four independent hidden rack/bag worlds. In each world, the same hidden assignment was paired across both root actions and both continuation policies (max-score/leave greedy and depth-1 6x12 SearchAgent with 200 ms cap): **128/128 terminal rollouts**. The independent replay check had no errors; a same-world repeated cell reproduced its full public action trace and terminal score. An independent artifact audit confirmed 8 views, 32 paired world groups, 4 cells per group, common world IDs, complete terminal status, no hidden-state fields, and all source-freeze hashes matching.

- Eligible views: **8** (from seeds 12960001-12960009; first eligible state per seed)
- Useful views with nonzero mean W/D difference under both continuations: **5**
- Those 5 had matching preference signs across continuations: **5/5 (100%)**
- Remaining 3 views were tied under at least one continuation and do not count toward sign agreement
- Trajectory collection: **9.73 s**; sum of rollout simulation wall: **74.91 s**
- Learner-data gate: **PASS** (>=6 views, >=4 useful views, sign agreement >=75%, complete paired worlds)

The direction was mixed: max-score beat the champion root on one of the five stable views and lost on four. This is sparse action-specific evidence, not a general error rate or policy-strength improvement. Four worlds/view give coarse labels and the continuations are local approximations; do not interpret them as opponent strength. Passing only justifies a larger disjoint train/holdout experiment. No model has been fit or integrated.

Artifacts: `M1296_on_policy_counterfactual_advantage_preregistration.md`, `M1296_source_freeze.json`, `M1296_views.json`, `M1296_counterfactual_progress.jsonl`, `M1296_counterfactual_summary.json`, plus excluded `M1296_smoke_*` artifacts. Runner: `mitsake/scripts/m1296_on_policy_counterfactual_pilot.py`.
