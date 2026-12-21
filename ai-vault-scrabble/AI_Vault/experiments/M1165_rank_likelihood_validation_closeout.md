# M1165 closeout: rank likelihood predicts held-out Quackle choices

**Result: PASS FOR POSTERIOR SCREEN ONLY.** The geometric static-rank model was fit on 467 Quackle plays from M1126 clusters 1–30 (λ=0.262) and evaluated without tuning on 150 plays from disjoint control traces in clusters 31–40. Mean held-out NLL was 2.372 nats/action, versus 3.202 for the top-23 baseline and 6.349 for uniform legal choice. Improvement over the better baseline was **0.830 nats/action**, cluster-bootstrap 95% CI **[0.610, 1.044]**. Top-1/top-5/top-23 rates were 41.3%/72.0%/99.3%. The preregistered ≥0.10 and CI-lower>0 gates both passed.

Advance only to a research-only hidden-rack posterior screen. This is action-likelihood calibration with the actual rack known; it does not demonstrate accurate rack inference, better root choices, strength, or a production change. The 10 held-out clusters are development traces, and Mitsake KLV2 may differ from Quackle's private static evaluator. No matches/seeds/defaults changed.

Artifacts: `M1165_rank_likelihood_validation_preregistration.md`, runner, and `M1165_rank_likelihood_validation_results.json`. The result records input/code hashes.
