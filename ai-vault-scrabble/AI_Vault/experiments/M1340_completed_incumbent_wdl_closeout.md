# M1340 closeout — threshold-8 incumbent with W/D/L censor bounds

The 128-seed self-play stream produced 40 eligible public bag-empty states; the first 24 by seed were analyzed. Threshold-8 exact search with completed-root preservation changed **17/24** champion actions and completed **12/24** bounded solves. Mean measured decision wall was **1,391.6 ms** candidate versus **9.7 ms** champion.

All distinct changed-action continuations received exact fixed-state W/D/L proofs within 10 seconds. There were **zero proof timeouts**, **one strictly proven positive match-point transition**, and **zero strictly proven negative transitions**. Including unchanged actions, candidate-minus-champion mean was **+0.0417 match points/root**. The conservative paired-root bootstrap interval was **[0.000, +0.125]**; its lower endpoint did not exceed zero.

**CLOSED / POSITIVE BUT INCONCLUSIVE / NO EXTERNAL STRENGTH CLAIM.** The preregistered advancement gate failed. No production source or default changed, and M1337 terminal values were not opened or reused. The outcome reference was complete; the remaining uncertainty is sparse W/D/L lift, not censored continuation proof. Any future confirmation requires a new registered cohort and the existing fair-clock Macondo adoption gates.

Evidence: `M1340_outcome_endgame_policy_preregistration.md`, `M1340_completed_incumbent_wdl.json`, and `mitsake/scripts/m1340_outcome_endgame_policy.py`.
