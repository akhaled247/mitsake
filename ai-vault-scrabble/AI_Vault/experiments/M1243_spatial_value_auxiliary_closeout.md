# M1243 closeout ? no advance

The fixed CPU fit and one-shot held-out gate completed successfully. The candidate used two next-action square heads; its identical WDL-only control and candidate were evaluated on the frozen 400-game, 10,223-position held-out set.

Held-out mean WDL log loss was 0.459398 (control) and 0.454981 (candidate), an absolute improvement of 0.005385 and relative improvement of 1.163%. The preregistered paired percentile bootstrap over 400 game seeds (20,000 resamples, seed 124303001) yielded 95% CI [-0.002005, +0.012900]. The relative threshold passed, but the interval includes zero, so the registered GO_FURTHER_DIAGNOSTIC rule failed. Accuracy was 0.787831 vs. 0.788223; class counts were 5,107 losses, 29 draws, and 5,087 wins. No predictive result establishes playing strength.

The candidate is 362,246 bytes with 86,917 parameters. CPU latency was 2.057 ms vs. 1.907 ms for a single state and 10.067 ms vs. 10.136 ms for batch 12. Latency was descriptive and cannot substitute for the failed predictive gate.

The model package is closed: no root-transfer screen, production integration, default change, or champion claim. Frozen data, evaluator, fit result, model hashes, and bootstrap output are in `M1243_heldout_evaluation.json`, `M1243_fit_result.json`, `M1243_fit_retry_eval_preflight.json`, and the adjacent `M1243_models/` directory. Preregistration: `M1243_spatial_value_auxiliary_preregistration.md`.
