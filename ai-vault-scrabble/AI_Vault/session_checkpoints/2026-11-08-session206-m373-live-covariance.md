# Session 206 ? M-373 completed; empty-bag design failure

## Disposition

M-373 completed all 40 observation games on seeds `20266519-20266558` against M-357 `macondo-simming`, balanced seats. M-310 passed: 40/40 games valid, 471 search turns, 471/471 unseen-multiset checks, no privacy violations.

The analyzer completed eight eligible roots (64 worlds/root), but every empty-bag root has a fully determined opponent rack: all public unseen tiles are in that rack. The 64 generated worlds differed only in tile order. All candidate return variances were zero, all paired-difference spans were zero, and the variance ratio was undefined. The result is **design infeasibility**, not a negative or positive covariance finding. See [`M-373 results`](../experiments/M-373_paired_return_covariance_results.md), integrity JSON, observation panel, trace, and analysis JSON.

## Analyzer incident

The first analyzer invocation failed before writing output because the report formatter hard-coded 12 candidates despite the frozen `min(12, legal_count)` pool. It also warned when the variance-ratio mean was undefined. The output formatter was corrected to use actual candidate count and serialize the undefined case as null. No analysis choices or data selection changed. Original precollection analyzer hash: `AD0923287F5C7699642BE21E362A3D683AA4E388FAD46CE43379F907845DC1B4`; corrected analyzer hash: `38E7355550163F8F19A08E979A7A219B07C7392E98AAACFEE3FED561FE791159`. Both attempts and correction are documented in the preregistration.

## M-374 follow-up (registered and frozen)

M-374 now preregisters shared-world return covariance on fresh **bag-positive** NWL23 states. Select roots with bag count > 0 and seven/eight combined rack tiles; sample opponent racks uniformly without replacement from the public unseen multiset, whose size must equal opponent rack size plus bag count. Subtract each sampled opponent rack and leave the residual as the draw bag for the existing native `legal_state` evaluator. Share the sampled rack and deterministic world seed across candidates. Verify the rack worlds contain multiple distinct multisets and assert at least one residual bag tile before evaluating. Use a fresh M-357 cohort starting at seed `20266559`; no reuse of M-373 outcomes for tuning. Require at least eight complete roots, preregister caps and failure handling, and make no strength or anytime-confidence claim.

Champion, production defaults/routing, M-301 seal, and EX-182 court are unchanged. No commits.


M-374 analyzer is `mitsake/scripts/m374_bag_positive_return_covariance.py` (SHA-256 `38591B9C12C58F46919A8D372E85B08B3B97776DAA0B8851A100CD93DAC975BC`). Its full source/runtime hashes and collection command are in [`M-374 preregistration`](../experiments/M-374_bag_positive_return_covariance_preregistration.md). Seeds `20266559-20266598` are reserved; next fresh seed `20266599`. Collection is the active next action.


## M-374 interrupted by explicit user pause

The user paused the research goal during collection. The panel process tree was no longer present on inspection. Preserve the partial trace at `experiments/traces/M-374_paired_covariance_observation_20266559.jsonl`: 644 JSONL rows, game indices 0-27, seeds 20266559-20266586. The 40-game cohort did not complete. No M-310 audit, root extraction, or M-374 analyzer ran; make no inference from these rows. Under the frozen no-retry/no-substitution policy, retire the entire reserved block `20266559-20266598`; next fresh seed is `20266599`. If resumed, register a new cohort and preregistration amendment before collection. M-374 implementation/preregistration remain preserved. Champion, production defaults, M-301 seal, EX-182 court, and Git history remain untouched.
