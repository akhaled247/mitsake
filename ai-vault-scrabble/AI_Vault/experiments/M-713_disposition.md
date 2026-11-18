# M713 disposition: pilot covariance-gated shared-world sampling

**Date:** 2026-11-17. **Primary family:** Compute allocation, sampling, and metareasoning (streak 1 after M712 Evaluation). **Status:** Registered advancement gate not met; inconclusive.

## Protocol and integrity

Retry2 froze the implementation before local seed invocation (SHA-256 `fa6dc74470376343955bb8991bb4f41eac6e6d2775eb5c2724a99d71ec50219d`). Focused tests passed 4/4, both synthetic covariance branches exercised at exactly 768 calls/method, and real native smoke verified 12-candidate Python/Rust parity, legal fixed-world repeatability, board immutability, and public inventory.

The development source-game frame reached its fixed quota of 20 roots after 144 games. The heldout frame reached its fixed quota after 208 games, and collection began only after the development analysis was frozen with `heldout_accessed=false`. Each split then completed 20/20 roots within its 14,400-second cap: development 1,424.46s and heldout 1,503.35s. Every root completed 768 discovery calls per method and 256 holdout worlds/action. Canonical cohort/results checksums, deterministic RNG-ID disjointness, candidate parity, branch contracts, call counts, covariance symmetry, and variance checks passed.

Three process corrections are preserved. The original implementation freeze was invalidated before data because a referenced slate changed; retry1 was invalidated before use after omission of preregistered runtime/covariance reporting. Retry2 is the sole used freeze. The frozen collector had a terminal publication `NameError` after fully writing its development temp artifact; the payload checksum and freeze linkage passed, then it was moved byte-for-byte into place. Heldout used the same frozen collector through the documented alias wrapper. The initial analyzer stopped before score analysis because it incorrectly required unique sampled rack hands. Amendment 01 replaced that check with verification of unique, disjoint deterministic world/evaluator RNG IDs; this corrected analyzer was used for both splits and its hash is included in the development analysis freeze. None of these corrections changed the registered method, seeds, thresholds, or data.

## Results

| Split | Independent uniform mean regret | Paired uniform mean regret | Covariance-gated mean regret | Adaptive minus paired (95% root bootstrap) | Adaptive branches |
| --- | ---: | ---: | ---: | ---: | --- |
| Development, n=20 | 0.6145 | 0.0092 | 0.0092 | 0.0000 [0.0000, 0.0000] | 17 shared / 3 independent |
| Heldout, n=20 | 0.6894 | 0.1030 | 0.1030 | 0.0000 [0.0000, 0.0000] | 20 shared / 0 independent |

The heldout treatment selected the same candidate as paired uniform on every root; its simple regret and oracle-match rate were identical. The registered primary advancement rule required mean delta at most -1.0 and bootstrap upper endpoint below zero. Neither condition passed. The lower endpoint was not greater than zero, so the registered evidence-against rule also did not pass. **Disposition: inconclusive; do not advance or retest unchanged.**

Paired uniform's lower descriptive regret versus independent uniform is secondary and cannot substitute for the primary gate. Mean paired/independent pairwise action-difference variance ratio was 0.445 heldout, while adaptive/paired was exactly 1.0 because every heldout pilot selected the shared branch. These are diagnostic results for the frozen depth-2 evaluator and selected 12-action support, not a strength estimate or general policy guarantee.

## Seed and promotion disposition

Retire development seeds 7130201-7130344 as used; the remainder 7130345-7130450 was uninvoked after quota and is retired unused. Retire heldout seeds 7131001-7131208 as used; 7131209-7131250 was uninvoked after quota and is retired unused. No seed replacement or reuse. No Macondo/EX-182 games, hidden rack labels, production defaults, champion settings, or strength claims were involved.

## Artifact index

- Preregistration, prior-work audit, retry amendments, collection-publication amendment, and analysis-integrity amendment: adjacent `M-713_*.md` files.
- Authoritative freeze: `M-713_implementation_freeze_retry2.json`.
- Tier1 record: `M-713_tier1_validation.json`.
- Split cohorts: `M-713_development_cohort.json`, `M-713_heldout_cohort.json`.
- Frozen-stage evaluation output: `M-713_development_results.json`, `M-713_heldout_results.json`.
- Analysis: `M-713_development_analysis.json`, `M-713_heldout_analysis.json`; preregistered staging barrier: `M-713_development_analysis_freeze.json`.

Next: create a new three-family slate under the research-diversity policy. Preserve M713's finding that unconditional paired worlds materially reduced selection regret relative to independent sampling in this diagnostic, while covariance sign gating added no heldout value because it selected paired continuation on all 20 heldout roots. Do not retune the gate on these opened roots.
