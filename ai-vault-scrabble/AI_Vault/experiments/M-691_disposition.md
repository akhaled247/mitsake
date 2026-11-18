# M691 disposition: paired-scenario value of computation

**Date:** 2026-11-16. **Primary family:** Compute allocation, sampling, and metareasoning (family streak 2 after M690). **Disposition:** preregistered development synthetic gate failed; heldout remained unopened; Scrabble hypothesis untested.

## Integrity and freeze

The algorithm, generator, Tier 1 suite, and amendments were frozen before synthetic result generation. Freeze SHA-256: `b1d93d853748e64e201d9e997c11c49104b213afd8c715d5186eeb79b1b40588`. Python 3.13.3 / NumPy 2.5.2. Tier 1 passed 6/6 (`M-691_tier1_results.json`, SHA-256 `526a15cd412430c200493d0796ed86db6fed3413c128dc004eb2e354462321a4`).

## Development result

The one-shot 500-replicate-per-law development run completed across all four registered synthetic laws (2,000 independent replicates total). The adaptive policy stopped after a mean 8.104 common scenario vectors versus the uniform baseline's 128, a reduction of 119.896 vectors (paired 95% bootstrap CI [119.877, 119.913]). However, its mean simple regret was 0.3961 versus 0.0139 for uniform-128; the paired VOC-minus-uniform delta was **+0.3822** (95% paired replicate-bootstrap CI [+0.3443,+0.4215]), exceeding the registered +0.25 noninferiority margin. The preregistered gate therefore failed, and heldout was not opened.

Per-law regret deltas were +0.652 for clear independent Gaussian, +0.1428 for close correlated Gaussian, +0.714 for a high-variance suboptimal action, and +0.020 for skewed bounded discrete. The discrete posterior-best Brier score was 0.1015 (below its 0.50 rejection threshold). The policy stopped at exactly eight scenarios on all 500 discrete-law replicates and on most other replicates. Thus the synthetic miss is concentrated in premature stopping on separated or high-variance cases; the aggregate evidence directly falsifies this frozen threshold/model combination. It does not establish that all VOC methods fail.

Full artifact: `M-691_development_results.json`; result SHA-256 `15edf6f3d72c914ddbd7cf6a8710ac015abae1a0d84412d26e467213a7443148`. No heldout synthetic split, Scrabble position, source seed, or rack label was used. No model tuning or threshold change is authorized on these development rows. No production/default/champion/EX-182 change.

## Interpretation and next route

The Gaussian posterior VOC implementation saved nearly all sampling work by stopping at its minimum count, but sacrificed too much action quality. This is a falsification of M691's registered policy. The sample-size reduction is not a success when regret is materially worse. Keep the code and result as a negative stepping stone; do not repair the threshold and then claim the same hypothesis confirmed.

Compute allocation has reached a two-experiment family streak (M690/M691); the next substantive hypothesis must use another primary family. The three-family slate selects fresh low-bag rack-prediction calibration under Belief state, using the corrected exact prior and fresh local NWL23 self-play, because M680 never produced prediction scores and M679 later established a fast exact shared-likelihood path. M680's sealed/failed Macondo data remain forbidden. See `M-691_post_disposition_three_family_slate.md`.
