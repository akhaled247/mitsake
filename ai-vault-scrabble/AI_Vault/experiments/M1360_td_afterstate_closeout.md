# M1360 closeout — linear fitted TD(λ) afterstate value

**Disposition: stop before action testing; no model integration.**

The frozen CPU model used 120 fresh training games (2,962 afterstates), 24 disjoint validation games (587 afterstates), the M1122 public feature representation, λ=0.7, γ=1, ridge 0.1 and 30 fixed fitted-TD passes. Validation residual MAE was **85.45**, versus **49.64** for the training-mean constant baseline; RMSE was 106.46 and prediction/target correlation was 0.053. Prediction mean/SD were −45.32/80.08 versus target −17.72/68.89. This is too poor to make an action-ranking screen informative, so no holdout action roots or terminal outcomes were opened.

The self-play and terminal labels passed smoke and seed/split checks. The registered action gate is not claimed as passed or failed; the route stopped at a clear validation failure before that stage. No feature/hyperparameter tuning, engine integration, source/default change or official seed use. This does not refute TD learning generally; it rejects this fixed linear model and data scale. Evidence: `M1360_source_freeze.json`, `M1360_smoke.jsonl`, train/validation JSONL, `M1360_fit_results.json` and `M1360_td_model.json`.
