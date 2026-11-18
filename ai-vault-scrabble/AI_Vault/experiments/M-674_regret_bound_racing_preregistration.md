# M674 preregistration: uncertainty-directed regret racing over action-model pairs

**Status:** Hypothesis selected from `M-673_post_disposition_three_family_slate.md`; primary family Compute allocation, sampling, and metareasoning (streak 1); secondary family Opponent action/reply policy. Collection details are frozen by amendment 01. The heldout M673 utilities are closed to tuning. Do not reuse any M673 root, cohort, seed, fitted parameter, or observed treatment result.

## Hypothesis and mechanism

M673 used the same fixed 32 hidden-rack worlds for every root action under each of three reply models. That fixed allocation may spend calls on actions whose estimates cannot change the minimax-regret choice while leaving decision-relevant actions too noisy. M674 tests whether a two-stage, decision-relevance allocation lowers independent worst-case regret at exactly the same 1,152 selection calls/root.

Use the existing frozen M673 action support, reply models `{max_score, score_top3_uniform, equity_softmax_all}`, native depth-2 evaluator, legal hidden-rack sampler, and independent 256-world reference. Both arms see the same ordered 384-world selection stream. Each action's sampled worlds are the prefix of that common stream; its three model utilities for one action/world form one allocation block and cost exactly three evaluator calls.

**Control:** fixed robust minimax regret with 32 action/world blocks for each of 12 actions (384 blocks x 3 models = 1,152 calls). This is M673's treatment selector on a fresh M674 cohort.

**Treatment: uncertainty-directed regret racing.** Start with 8 blocks/action (96 blocks, 288 calls). From the pilot, compute each action's estimated worst-case regret

`r_i = max_m(max_j meanU[j,m] - meanU[i,m])`

and its sampling uncertainty proxy

`u_i = max_m(s_i,m / sqrt(n_i))`,

where `s_i,m` is the sample standard deviation of that action's utilities under model m and `n_i` its block count. At each subsequent allocation step, let `r_min = min_i r_i` and `u_max = max_i u_i`. The contender set is all actions satisfying `r_i <= r_min + 2*u_i + 2*u_max`. Allocate the next block to the contender with greatest `u_i`; ties use the frozen stable action-ID order. Recompute means, regrets, uncertainties, and contenders after every block. Allocate until exactly 384 total blocks have been used. Select the action with minimum final `r_i`; ties use the same stable order. If sample variance is undefined at the eight-block pilot, treat it as zero; if every uncertainty proxy is zero, allocate remaining blocks to the current minimum-regret action, tie-broken by stable order. No tuning of constants after preregistration.

This is a prespecified sampling heuristic, not a confidence-sequence guarantee. The uncertainty proxy is used only to direct computation. The independent reference, not internal confidence intervals, supplies the primary outcome.

## Falsifiable predictions and limits

Prediction: at equal evaluator calls, treatment lowers heldout worst-case regret versus the fixed 32-world/model robust selector, with the strongest relative benefit on roots where the pilot has several near-tied robust actions and unequal utility variance. A null result, a positive treatment-minus-control mean, or no allocation concentration on decision contenders fails to support the mechanism. This diagnostic does not claim general match strength and does not authorize production integration or a competitive panel.

The method may fail because empirical variance is a poor proxy for decision value, adaptive allocation biases the internal sample means, the contender rule starves a true robust action, or reply-model mismatch dominates sampling noise. The independent reference protects the comparison from internal estimation bias but does not fix a poor target model set.

## Experimental gates

1. **Synthetic mechanism gate:** known-payoff matrices with (a) a clear robust winner, (b) a near tie with deliberately heterogeneous action/model variances, and (c) all-zero variance/tie behavior. Verify deterministic replay, legal stable ties, 384 blocks and 1,152 calls for each selector, and identical action support/world stream. Verify treatment preserves the clear robust winner on repeated fixed synthetic matrices and directs extra blocks to unresolved contenders in case (b). If any condition fails, stop before collecting Scrabble positions.
2. **Fresh Scrabble diagnostic:** 30 legal NWL23 root positions from 30 new Macondo v0.13.9 source games, ten each from HASTY/SIMMING/ELITE, five/profile development and five/profile heldout. One root per game; public trajectory eligibility; no outcome or opponent-rack inspection. Fresh seeds begin at 20296208 and must be explicitly reserved before collection. Do not reuse M673 trajectories/seeds. ELITE's dependence on SIMMING_BOT must remain disclosed.
3. On every root, require the same 12 legal root action IDs and common selection worlds across both arms; require exact 1,152 selection calls/arm and the independent reference's 256 worlds x 12 actions x 3 models = 9,216 calls. Any support, legality, accounting, or reference-integrity failure invalidates the diagnostic.
4. Freeze implementation and cohort hashes before development evaluation. Freeze development utilities, analysis, and analyzer before opening heldout values. Heldout primary metric: treatment minus control difference in worst-case reference regret, averaged equally across profiles/source games. Use the same 10,000-replicate stratified source-game percentile bootstrap approach as M673, with fresh seed derived from M674's cohort hash and literal `M674-heldout-bootstrap`.
5. **Pass:** heldout mean <= -1.0 point and 95% bootstrap CI upper endpoint <0. **Evidence against:** CI lower endpoint >0. Otherwise inconclusive. A pass establishes only diagnostic advancement; any strength test requires a separate preregistration, fresh competitive seeds, and current promotion gates.

## Budget and stop rules

Use four fixed root workers for both arms. Maximum collection wall time 45 minutes and combined development plus heldout evaluation wall time 3 hours, including analysis/freezes. Same worker count and deadline for both arms; preserve partial outputs on failure. If fewer than eight eligible roots/profile or fewer than 30 total, classify infeasible and do not replace games or profiles. Retire every reserved seed after any launch/integrity failure. No threshold changes, retries on spent seeds, or outcome-based amendments.

## External transfer

Kaufmann and Koolen's BAI-MCTS summarizes deeper search with confidence intervals and applies a best-arm procedure at root actions (NeurIPS 2017, https://proceedings.neurips.cc/paper_files/paper/2017/file/a6d259bfbfa2062843ef543e21d7ec8e-Paper.pdf). This motivates allocating computation to unresolved root decisions. Their stochastic-tree best-arm setting does not establish guarantees for correlated Scrabble rack worlds, maxima over several reply models, or the preregistered heuristic above. No external code is copied. The smallest transfer is the synthetic matrix gate followed by equal-call fresh-root evaluation.

## Constraints

No production defaults, champion registry, EX-182 reference, Macondo ladder, or promotion thresholds may change. M673 heldout utilities are not training, tuning, or confirmation data. Keep the current guarded legacy Rust depth-1 6x4 champion and all existing promotion gates intact.
