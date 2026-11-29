# M833 preregistration: adaptive blank-stratum allocation on fresh roots

**Date:** 2026-11-22. **Primary family:** Compute allocation, sampling, and metareasoning. **Secondary:** root action evaluation. **Streak:** same-family follow-up to M831/M832; justified by M832's strong all-gates synthetic result and explicit preregistered authorization for fresh-root transfer. This tests a new real-value domain, not a threshold or parameter retune. **Tier:** bounded local mechanism diagnostic only.

## Hypothesis and falsifier

M832's adaptive rule estimates within-blank-count action-contrast dispersion and allocates 64 hidden-rack worlds by the exact registered index. Hypothesis: with the M736 legal-state depth-two value kernel on fresh reachable NWL23 roots, this rule lowers held-out centered 12-action value error versus M831's fixed proportional `{54,9,1}` sampler, without a material increase in selected-action reference regret.

Falsify practical transfer if adaptive aggregate held-out centered contrast MSE is not at least 10% lower, fewer than four of six root means improve, or adaptive reference regret is worse on more than two roots. Report cluster-bootstrap uncertainty over the six roots; the fixed thresholds are diagnostic gates and do not establish population strength. Any capture, integrity, or resource stop before all six roots is a feasibility result, not algorithm evidence.

## Cohort and value generation

- Use local NWL23 and `RandomAgent(mode="plays")` games with fresh diagnostic seeds 8330101-8330200. Capture the first public decision per game with a seven-tile acting rack, positive opponent rack, bag count 1-20, and legal-play count in the existing low (12-99), medium (100-299), or high (>=300) bands. Capture two distinct games per band; if all six roots are not captured by seed 8330200, stop without any value evaluation.
- At each root construct the parity-checked, unique legal top-12 `equity_score_union` support and evaluate all 12 actions on common hidden-rack worlds using `native_diagnostic_depth2_trial_values(..., transition="legal_state")`.
- Exact hypergeometric probabilities for blank-count strata `h=0,1,2` come from the public unseen finite tile multiset. For each of three independent estimator replicates, pre-generate 64 conditional worlds per stratum. The adaptive and fixed estimators share these worlds within each stratum. The adaptive policy is allowed to inspect only values as its sequential allocator selects them; unselected bank entries are not used by its index. Each estimator consumes exactly 64 worlds/replicate. Adaptive initializes two per active stratum, then uses M832's unchanged `p_h/n_h * (s_h + 4/sqrt(n_h))` rule and lower-h tie break. The fixed control consumes `{54,9,1}` worlds. Both estimate `sum_h p_h * within-stratum action mean`.
- Generate a separate 256-world uniform-without-replacement-rack reference set per root, disjoint in rack/evaluator-seed key from all development banks. This is a noisy held-out reference, not an exact oracle. The full generated bank is evaluated once as a common diagnostic workload; per-estimator budgets count only the 64 worlds each policy consumes. Report both logical worlds and actual batch/runtime cost.
- Freeze world generation seeds from each root identity and preregistered stream offsets. No arm-specific candidate set, coefficient fit, bonus adjustment, or root replacement is allowed after outcomes.

## Metrics and gates

Primary metric: per-root mean across three replicates of the mean squared error between each estimator's 12 values centered by its own action mean and the independently held-out reference values centered by their reference action mean. Aggregate roots equally. Secondary: root-wise MSE change, reference simple regret of each estimator's selected action, selected-action agreement with reference best, blank-stratum sample counts, within-stratum contrast dispersions, paired root bootstrap 95% intervals, and actual evaluation/runtime cost.

Transfer gate: at least 10% lower aggregate centered contrast MSE, lower mean MSE on at least 4/6 roots, and worse mean reference regret on no more than 2/6 roots. Report the 95% root-cluster bootstrap interval regardless of gate; no inferential claim beyond this six-root diagnostic. Any gate failure closes the exact bonus-4 rule for this kernel/cohort and does not authorize parameter tuning on these roots.

## Integrity, resource bounds, and interpretation

Before values verify source and runtime hashes, local lexicon hash, exact blank probabilities and small-bag brute-force parity, conditional rack blank counts, all six cohort quotas, public unseen-tile conservation, unique legal candidate identity and native/Python support parity, finite-value matrix shape, distinct-world keys, public-view immutability, deterministic adaptive replay, and exact 64-world arm conservation. Stop before outcome scoring on any failure.

Hard caps: 500 seconds total including capture and 100 seconds per root. Persist capture, frozen inputs, progress after each root, results, telemetry, and a post-run manifest. Refuse output overwrite. If a cap fires, retain completed rows but classify the experiment as resource-incomplete; do not analyze a partial cohort as a pass.

No Macondo process, competitive seed, cloud transfer, SearchAgent integration, production-default change, champion promotion, or strength inference is authorized. All NWL23 processing stays local under the existing rights boundary.

## Reproduction

From the repository root, run `mitsake/.venv/Scripts/python.exe ai-vault-scrabble/AI_Vault/experiments/m833_adaptive_strata_fresh_root.py`. The runner verifies the pre-capture freeze and refuses to overwrite artifacts.
