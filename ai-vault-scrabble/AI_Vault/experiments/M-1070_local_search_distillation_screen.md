# M1070 local search distillation screen

**Decision: do not train or integrate a reranker yet. The proposed teacher is too unstable at the action-ranking level for this small replay cohort.**

I split each frozen M1066 position's 32 independent matched continuation worlds into halves of 16 and recomputed admitted-root means. The top admitted action agreed in only **3/7** positions. Across non-tied admitted-root pairs, half-sample preference agreed **223/295 (75.6%)**; median across-position Pearson correlation of root means was **0.796**. Using all 32 worlds, the reference-best action matched budget96's live action in **1/7** positions. These are small, reused M1066 loss/control views, so they are a teacher-reliability warning, not a population estimate.

The only independent M1065 reranker holdout available is M1069's already frozen six-view screen. That hand-built frontier model changed **2/6** budget96 decisions at **1.005 ms mean** feature cost; fresh 32-world checks were **-5.40** utility (95% CI [-14.43, 3.37]) on the loss and **+2.10** ([-4.08, 9.07]) on the control. It did not establish gains or promotion of a good excluded move. M1066's sampled outside-root equity/score sentinels were below the best admitted root in all seven positions, but this is not a complete legal-move exclusion test.

**Disposition:** no distilled model, source change, self-play, or seeds. A train/test claim against base equity and budget96 is not supported by the available held-out teacher labels; do not infer it from the two M1069 changed decisions. Next useful step is obtaining more independent teacher worlds on a prospectively frozen, seed-cluster-disjoint replay cohort, then comparing a small learned reranker with both baselines. M1038 remains held and untouched.

Reproduce the reliability calculation from `M-1066_matched_continuations.jsonl`: for each row and action, average `reference_values[:16]` and `[16:]`, restrict top-choice and pair-sign checks to `admitted` actions, and calculate the across-action correlation per position. Heldout metrics are in `M-1069_premium_frontier_disjoint_screen.json` and `M-1069_premium_frontier_changed_action_reference.json`.
