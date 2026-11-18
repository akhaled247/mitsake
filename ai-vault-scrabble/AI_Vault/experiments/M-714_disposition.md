# M714 disposition: counterfactual value distillation

**Date:** 2026-11-17. **Primary family:** Evaluation, utility, and learned value/policy models (streak 1 after M713 Compute). **Status:** inconclusive; no advancement.

## Result

The frozen ridge model did not demonstrate lower action regret than static equity. The registered improvement gate required model-minus-equity regret <= -1.0 and a bootstrap upper bound below zero. The observed delta went in the opposite direction, but the lower confidence endpoint was exactly zero, so the registered evidence-against gate was not met either. Classify the result as inconclusive.

| Measure | Result |
| --- | ---: |
| Heldout roots | 20/20 |
| Calls per root | 1,536 (128 worlds x 12 actions) |
| Model regret | 1.8371 points/root |
| Static-equity regret | 1.2643 points/root |
| Model minus equity regret | +0.5728 points (root bootstrap 95% CI [0.0000, +1.2911]) |
| Oracle action match | Model 65%; equity 75% |
| Model inference p95 | 0.286 ms (runtime guard passed) |
| Advancement gate | **INCONCLUSIVE** |

Regret is against the best mean among the same frozen 12 actions under the 128 heldout common worlds. This finite-reference diagnostic is not a full-legal-move or game-theoretic oracle.

## Integrity and protocol record

- Tier1 passed 7/7 registered checks; focused pytest passed 2/2; Python compilation passed.
- Implementation/runtime/native freeze SHA-256: `223d053e2f2171c5e9a810527fc7fc04a30d0c2245abe8fa5237fd83668e7e13`.
- Development: 40 roots from 192 games; exactly 288 calls/root. Results SHA-256: `2a977ad7c9d2e58a6cd24d62734d8e492ff674068d72e200052cc97479e9465f`.
- Development model and label-blind analysis were frozen before heldout collection. Model SHA-256: `b5fe18b26a25c9a44a1a71d1b70b7efc14457b2db4374e61e69af097ed4c4b72`; development analysis freeze records `heldout_accessed: false`.
- Heldout: 20 roots from 72 games; exactly 1,536 calls/root. Results canonical SHA-256: `72053e11b4322d6aad10ce506e7850ec014ef98b96261f2ea128b17e2804573c`.
- Before metric analysis, an integrity amendment repaired a digest check that compared the runner's complete model-file SHA with the model's embedded canonical-body SHA. The check now validates both digests independently. Amendment `M-714_pre_analysis_integrity_amendment.json` records old/new analyzer hashes, heldout artifact hash, the frozen implementation hash, and confirms no outcomes were inspected or criteria changed. The corrected one-shot analyzer passed cohort/result/model linkage, exact-call, finite-value, and discovery/heldout RNG-disjointness checks.
- Analyzer provenance is preserved separately because the original pre-collection freeze is immutable; see `M-714_heldout_analysis_provenance.json`.

## Interpretation and limits

The fitted model's descriptive training RMSE was 7.6222 and MAE 5.9521. These are training-only diagnostics. The heldout point estimate and oracle-match rate favor static equity, but the registered interval touches zero; do not report this as statistically supported harm. Possible causes include weak public features, target noise, distribution mismatch, regularization, or limited root count. This experiment cannot distinguish them.

The tested target was the frozen native depth-2 evaluator, not terminal utility or game strength. Roots came from RandomAgent-vs-GreedyAgent games and the fixed top-12 equity/score union. Do not integrate this model into SearchAgent, tune it on these roots, or claim stronger play. Any continuation needs a fresh preregistration and independent data.

## Seed disposition

Retire all registered local frames after the one-shot use. Development seeds **7140201-7140392** were used; **7140393-7140500** were unused. Heldout seeds **7141001-7141072** were used; **7141073-7141300** were unused. No replacements or retries. No Macondo seed was consumed; the next fresh Macondo seed remains **20296628**. No default, champion, official ladder, or EX-182 settings changed.

## Reproduction

From `C:\GitHub\scrabble\mitsake` using the repository venv:

```powershell
& .\.venv\Scripts\python.exe -m pytest tests\test_m714_value_distillation.py -q
& .\.venv\Scripts\python.exe scripts\m714_tier1.py
& .\.venv\Scripts\python.exe scripts\m714_collect_states.py --stage development
& .\.venv\Scripts\python.exe scripts\m714_run.py --stage development
$env:PYTHONPATH='C:\GitHub\scrabble\mitsake'
& .\.venv\Scripts\python.exe scripts\m714_analyze.py --stage development
& .\.venv\Scripts\python.exe scripts\m714_collect_states.py --stage heldout
& .\.venv\Scripts\python.exe scripts\m714_run.py --stage heldout
& .\.venv\Scripts\python.exe scripts\m714_analyze.py --stage heldout
```

Collection and value scripts are one-shot and refuse to overwrite existing artifacts. Reproduction after the fact is for audit only; do not invoke them again against the retired seed frames.
