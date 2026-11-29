# M834 preregistration: opening-root transfer of adaptive stratum allocation

**Date:** 2026-11-22. **Primary family:** Compute allocation, sampling, and metareasoning. **Secondary:** root action evaluation. **Status:** fresh phase-specific diagnostic. This does not reopen or alter M833's failed general-cohort result.

## Hypothesis and falsifier

M832's adaptive estimator outperformed fixed blank-stratum allocation in a bounded synthetic environment. M833 showed almost no average change on bag-19/20 roots because four roots had only one active stratum and none retained both unseen blanks. In M834, test the exact unchanged M832 allocator on opening roots where both blanks remain in the public unseen multiset and all blank-count strata `{0,1,2}` have positive probability.

Prediction: at equal 64-world estimator budgets, adaptive allocation reduces held-out centered 12-action value MSE over the M831 proportional `{54,9,1}` control. Falsify practical opening-regime transfer if aggregate reduction is below 10%, fewer than six of eight roots improve, or adaptive reference regret is worse on more than three roots. Report the root-cluster bootstrap interval regardless. This eight-root diagnostic does not establish all-phase strength.

## Root cohort

- Local NWL23 `RandomAgent(mode="plays")` games; fresh diagnostic seeds 8340101-8340200.
- Capture the initial decision only (`turn_index == 0`) when the acting rack has seven tiles, opponent rack size is seven, the board is empty, public unseen contains exactly two blanks, and there are at least 12 legal plays. Capture the first eight qualifying distinct games. If fewer than eight qualify by seed 8340200, stop before evaluator calls and classify as capture feasibility only.
- All roots are opening positions by design. Record rack identity, seed, action count, and exact public unseen multiset, but do not use private opponent-rack or bag order.

## Frozen estimator and reference design

- Use the parity-checked unique legal top-12 `equity_score_union` and the M736 native depth-two `legal_state` value kernel.
- Compute exact hypergeometric blank-count probabilities from the public unseen multiset. Every root must have all three active strata `{0,1,2}`; otherwise stop before values as a cohort-integrity mismatch.
- At each root, generate three independent replicate banks, each with 64 conditional rack worlds per stratum. Adaptive and fixed arms share the same stratum-specific world banks. Each estimator consumes exactly 64 worlds per replicate. Treatment initializes two samples per stratum and uses M832's unchanged `p_h/n_h * (s_h + 4/sqrt(n_h))` allocation rule, lower-h tie break, and action-centered sample-variance proxy. Control uses M831's exact `{54,9,1}` allocation and weighted stratum means.
- Use an independent 256-world uniform rack reference set per root, disjoint by rack/evaluator-seed key from development banks. It is a noisy reference, not an exact solution. The diagnostic harness evaluates the shared world bank once; report actual worlds/runtime separately from each arm's logical 64-world budget.
- No tuning of bonus, strata, candidate support, budget, phase criteria, or root cohort after outcomes. Preserve all roots and per-root results.

## Metrics and advancement gate

Primary: equal-root aggregate mean centered contrast MSE against the independent 256-world reference, averaging the three estimator replicates within each root. Secondary: root-wise MSE changes; selected action and reference simple regret; adaptive sample counts by stratum; paired root bootstrap 95% interval; action-vector contrast dispersion; actual batch and runtime cost.

Gate: at least 10% lower aggregate centered contrast MSE; lower MSE on at least 6/8 roots; and worse mean reference regret on no more than 3/8 roots. The interval is descriptive due the small root count. Gate passage authorizes only a separately preregistered multi-phase transfer cohort, not engine integration, match testing, or promotion.

## Integrity and resource limits

Freeze source/runtime/lexicon hashes before capture. Check small-bag brute-force probabilities, M832 deterministic selector replay, fixed/adaptive budget conservation, eight unique seed/game roots, empty-board/turn-zero identity, exact two-blank unseen accounting, public tile conservation, legal and parity-matched unique action support, finite matrix shape, distinct world keys, unchanged public view, and deterministic world-stream replay. Stop before outcome scoring on any failure.

Hard caps: 900 seconds total, including capture, and 130 seconds per root. Save roots, buffered per-root progress, result, telemetry, and hashes. Refuse overwrites. Resource or capture stops are not algorithm outcomes. No Macondo, competitive seeds, cloud transfer, default/champion changes, or strength inference. Keep NWL23 processing local.

## Reproduction

From the repository root run `mitsake/.venv/Scripts/python.exe ai-vault-scrabble/AI_Vault/experiments/m834_opening_adaptive_strata.py` once after the source freeze is written.
