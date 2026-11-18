# M703 disposition: fixed partial pooling of symbolic action ranks

**Date:** 2026-11-17. **Primary family:** Evaluation, utility, and learned value/policy models (consecutive streak 2). **Status:** integrity pass; preregistered advancement gate failed. No strength or production inference.

## Integrity and execution

Fresh local seed frames 7030201-7030360 and 7031001-7031160 were each used once. Collection produced 143 development and 134 heldout exact bag-empty positions, with development small/large contexts 33/110 and heldout contexts 32/102. All preregistered group/context floors passed. Exact labeling took 876.72 seconds for development and 227.55 seconds for heldout; ten seed-ordered development roots passed the independent recursive exact-value and legal-action checks.

Global and two context GP models each evaluated 2,048 unique programs. Global and contextual arms had exactly 16,087,040 candidate-action evaluations each. Program hashes were frozen before heldout labels. Artifact audit passed split disjointness, position/label hashes, exact maxima/action IDs, finite features, model/result provenance, and budget parity.

The initial Tier 1 run had one incorrect assertion in the rank-blend fixture (expected action index 2 when fixed rank arithmetic chose index 1). The failure and log are preserved; amendment 01 corrected only the test expectation. Retry Tier 1 passed 10/10; no data seed had been used before retry and freeze.

## Heldout result

Global model mean regret was **1.537 points/game**; hard context switching was **1.604**; fixed 0.25 partial rank pooling was **1.388**. The preregistered primary improvement, global regret minus pooled regret, was **+0.149 points**, with game-bootstrap 95% interval **[0.000, +0.448]**. This misses the >=0.25 point threshold and its lower endpoint is not above zero. Context deltas were 0.000 (small) and +0.196 (large); no context harm guard failed. Static equity regret was 5.201.

The fixed pool has a favorable but small, statistically inconclusive point estimate. It does not advance. Do not tune the 0.25 weight or refit on these heldout rows. The result is an offline endgame action-regret diagnostic, not playing strength.

## Disposition and routing

Retire all M703 source seeds 7030201-7030360 and 7031001-7031160. No replacements, pooling, Macondo, or strength inference. No default/champion/EX-182 change. Preserve the fixed pool as an unconfirmed stepping stone.

Evaluation-family consecutive streak is now 2. Under `RESEARCH-DIVERSITY-POLICY.md`, the next substantive hypothesis must use another primary family and be selected from a three-family slate. M703 reproduction: from `mitsake/`, set `SCRABBLE_ENGINE=rust` and run `scripts/m703_contextual.py` in the preregistered order; the data output and seeds are retired, so do not rerun.

## Artifacts

- Preregistration and source note: `M-703_partial_pooling_symbolic_rankers_preregistration.md`, `M-703_preregistration_amendment_01_rank-aggregation-source.md`.
- Initial failure and correction: `M-703_tier1_results.json`, `M-703_tier1_pytest.log`, `M-703_tier1_correction_amendment_01.md`, `M-703_tier1_retry1_results.json`.
- Freeze: `M-703_implementation_freeze.json`, embedded SHA-256 `1874b57043e8aeea276295321ab0d7f152ebc257f68767f6bd4035567d637a32`.
- Cohort, labels, programs, result: `M-703_data/collection_manifest.json`, `development_positions.json`, `heldout_positions.json`, `development_labels.json`, `heldout_labels.json`, `program_freeze.json`, `heldout_results.json`.
- Integrity audit: `M-703_integrity_audit.json` (PASS; result SHA-256 `04230922f84b2e960e02867ca04ef8a065e4b5d4fdd01830ae17562d278b09fb`).
