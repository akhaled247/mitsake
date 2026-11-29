# M827 disposition: cross-fitted rack-feature control variates

**Date:** 2026-11-22. **Family:** Compute allocation and sampling. **Status:** synthetic estimator mechanism gate passed; real-position diagnostic is the next tier. No engine or production changes.

## Frozen test and result

The registered one-shot experiment ran 5,000 replicates in each of aligned, null, and interaction synthetic families, with twelve actions and 64 shared rack scenarios per replicate. It used four centered, exactly standardized rack-composition controls, two-fold cross-fitting, fixed ridge penalty 1.0, and no coefficient tuning. The complete result and per-replicate progress are preserved in `M-827_crossfit_control_variate_results.json` and `M-827_crossfit_control_variate_progress.jsonl`; the source freeze and checksummed manifest identify the exact preregistration and script.

In the aligned family, treatment improved mean simple regret by 0.126852 synthetic points (paired bootstrap 95% interval [0.119938, 0.134492]) and reduced best-versus-runner squared error by 66.4%. Treatment bias was +0.00333. In the null family the treatment incurred a +0.01376 regret penalty (interval [0.010104, 0.017592]); this remained within the frozen robustness gate of 0.02 and the confidence bound below 0.05. In the interaction family regret improved by 0.108134 ([0.100988, 0.115070]); bias was -0.00728. The fixed-beta EX-271 ablation selected the same action as raw in every replicate, as expected under common scenarios.

All registered synthetic gates passed. The result supports a narrow mechanism claim: cross-fitted linear controls can improve move-ranking estimates when common-world action values have aligned rack-feature response, with a small measured penalty in the null family. It does not establish that real Scrabble rollout values exhibit this structure, does not establish strength, and does not authorize production integration.

## Disposition and next test

Advance only to the frozen, fresh-position diagnostic in M828: apply the unchanged estimator to reachable NWL23 roots using the M736 batch evaluator, disjoint fitting and reference worlds, and no Macondo or competitive-strength claim. Check whether the real evaluator's action contrasts have useful rack-feature covariance and whether cross-fitting improves held-out contrast estimates and best-action regret relative to raw common-world means. If this mechanism does not replicate on real positions, close this exact control set/estimator; do not tune against the M828 cohort.

Reproduction: from repository root, run `mitsake/.venv/Scripts/python.exe ai-vault-scrabble/AI_Vault/experiments/m827_crossfit_control_variate.py`. This is a one-shot seed 82701 synthetic run and refuses overwrites. Verify files against `M-827_crossfit_control_variate_manifest.json`; no rerun is needed for the archived result.
