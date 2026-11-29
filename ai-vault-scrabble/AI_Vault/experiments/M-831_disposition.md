# M831 disposition: blank-count stratification showed a modest synthetic signal

**Date:** 2026-11-22. **Family:** Compute allocation and sampling. **Status:** completed synthetic mechanism diagnostic; registered advancement gate failed.

## Integrity and results

The 100-tile finite-population probabilities for opponent-rack blank counts were `{0: 0.8642424, 1: 0.1315152, 2: 0.0042424}`. The frozen 64-world treatment allocation was `{0:54, 1:9, 2:1}`. Exhaustive small-bag hypergeometric checks, conditional blank-count sampling checks, and full-seed deterministic replay passed. The run completed 5,000 replicates in each of three synthetic families in 298.708 seconds, inside but close to the 300-second cap.

In the blank-aligned family, best-versus-runner contrast MSE fell from 0.144746 to 0.125446, a **13.33% reduction**, below the registered 15% gate. Mean simple regret improved by 0.014386 points with paired 95% interval [0.010436, 0.017970]. In the null family, treatment regret was 0.002368 points worse, with penalty interval [0.000378, 0.004524], within the registered robustness bounds. The misspecified blank-by-vowel family improved regret by 0.020748 points ([0.015834, 0.026064]). Maximum absolute treatment bias was 0.00739. The overall registered gate therefore failed only because the aligned contrast-MSE reduction missed its 15% threshold.

## Scientific disposition

The mechanism is not a null result: exact categorical weighting improved aligned simple regret with a positive paired interval and remained robust in the registered null family. It did not meet the preregistered advancement criterion. Close this exact 0/1/2-blank partition, minimum-one proportional allocation, and 64-world synthetic treatment without tuning or repeating seed 83101. Do not proceed directly to real-root integration. The result supports a new hypothesis that within-stratum variability or a richer composition partition may matter; this needs a distinct preregistered test.

This is synthetic estimator evidence only. It says nothing about real depth-two evaluator distributions or playing strength, and authorizes no SearchAgent integration, Macondo panel, promotion, or default change.

## Reproduction

Run `mitsake/.venv/Scripts/python.exe ai-vault-scrabble/AI_Vault/experiments/m831_blank_stratified_sampling.py` only as a read-only reference; the runner refuses to overwrite archived artifacts. Validate `M-831_manifest.json` for source, progress, result, telemetry, and freeze hashes. The deterministic replay passed; runtime telemetry records the near-cap execution.
