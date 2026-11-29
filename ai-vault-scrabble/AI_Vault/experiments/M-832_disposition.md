# M832 disposition: adaptive contrast allocation passed its synthetic gate

**Date:** 2026-11-22. **Primary family:** Compute allocation, sampling, and metareasoning. **Status:** registered synthetic mechanism gates passed; fresh-root transfer diagnostic authorized. This is not a strength result.

## Frozen run and integrity

The frozen implementation ran 3,000 paired replicates in each of three bounded synthetic families, with 64 rack worlds per arm. Seed 83201 and bootstrap seed 83202 were used as registered. All 9,000 progress records are present; freeze and post-run manifest hashes validate. Runtime was 75.93 seconds of the 300-second cap.

Small-bag exact blank-count probabilities matched brute-force enumeration; the conditional rack sampler returned the requested blank count; the fixed `{54,9,1}` and adaptive/oracle budget conservation checks passed. Repeated preflight allocation schedules agreed. A separate randomized fixture confirmed the incremental sufficient-statistic selector matches the direct sample-variance selector. Python bytecode compilation passed.

## Results

| Family | Adaptive vs fixed result | Gate interpretation |
| --- | --- | --- |
| Contrast-aligned heteroscedastic | Best-vs-runner squared-error reduction **31.01%**; mean regret **0.01733 vs 0.03373**; paired regret gain 95% bootstrap interval **[0.01359, 0.01915]**; selected-optimal **92.03% vs 85.63%** | Mechanism gate passed |
| Homoscedastic null | Mean regret penalty **0.00243**; penalty interval **[-0.00140, 0.00607]** | Null robustness passed |
| Heteroscedastic common-mode | Mean regret penalty **0.00080**; penalty interval **[0.00020, 0.00140]**; allocation-share TV from exact stratum probabilities **0.08327** | Common-mode guard passed (limit 0.10) |

Maximum absolute adaptive empirical best-action bias across families was **0.00329** (limit 0.02). Every registered gate passed. Under aligned heteroscedasticity, adaptive counts averaged `{0:43.35, 1:17.79, 2:2.86}` versus fixed `{0:54, 1:9, 2:1}`; the oracle Neyman reference averaged `{0:36, 1:23, 2:5}`. The oracle remains an unattainable diagnostic.

## Interpretation and limits

The frozen scalar proxy for within-stratum action-contrast variance successfully shifted work toward informative strata in the registered synthetic generator, improving selection regret and contrast error over M831's fixed allocation. The common-mode and null controls did not show material harm. This is evidence for the allocator mechanism under the synthetic distributions only.

It does not show that real Mitsake rack-world evaluator values have the assumed variance structure, that the proxy predicts useful action contrasts on reachable positions, or that the method improves Macondo match strength. No NWL23 root, Macondo process, competitive seed, production code, champion, or default was involved. Do not tune the bonus or synthetic families on seed 83201.

## Decision and next evidence

Record M832 as a synthetic gate pass, not as promotion. Its preregistration authorizes a separate, fresh-root transfer diagnostic. That diagnostic must freeze the root cohort, action-value path, compute budget, held-out worlds, uncertainty analysis, and failure criteria before observing outcomes. A root-level transfer pass would still not establish competitive strength; it would only support a later controlled strength experiment.

## Reproduction

Run `mitsake/.venv/Scripts/python.exe ai-vault-scrabble/AI_Vault/experiments/m832_adaptive_contrast_strata.py` once in a clean artifact directory. The runner refuses to overwrite result artifacts and verifies `M-832_source_freeze.json`. Inputs, progress, results, and telemetry are listed in `M-832_manifest.json`.
