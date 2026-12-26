# M1297 closeout

M1297 is closed with **no learner advance**. Its registered model-fit prerequisite failed: only 5 of 32 training views had stable nonzero terminal W/D preferences across both continuation policies, below the required 20; class counts were 4 champion / 1 max-score, below the six-per-class minimum. No model was fitted, and there is no held-out model score or engine-strength claim.

The initial implementation stopped before any rollouts because `Tile.points` does not exist. The error was corrected using `face_value`, and the exact frozen public views were resumed from a hash-checked byte copy under separate recovery artifact names. The recovery completed 352/352 view/world/policy cells and 704 terminal root traces; runner replay and deterministic-repeat checks passed. No seeds or states were regenerated.

A post-gate audit accidentally computed held-out stable-label summaries despite the training gate failure. This is disclosed in the results report and audit. Treat all held-out outcomes as exposed, quarantined, and retired. They cannot support any validation, tuning, or future reuse. No criteria were changed.

Evidence: `M1297_pairwise_counterfactual_policy_results.md`, `M1297_recovery_audit.json`, `M1297_recovery_summary.json`, `M1297_recovery_progress.jsonl`, `M1297_recovery_source_freeze.json`, and `M1297_protocol_amendment_01.md`.
