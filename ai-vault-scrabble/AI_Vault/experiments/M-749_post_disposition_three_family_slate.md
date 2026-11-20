# M749 post-disposition three-family slate

**Date:** 2026-11-20. M748 produced weak pilot/deep rank transfer on one legal root, but both width-12 supports were the same action set and each selected the heldout best action. Its durable pre-deep snapshot requirement was missed, so its values are exploratory only. Retire its root and rack worlds. Root-support streak=2; the next experiment must use a different primary family.

## Independent investigations

### A. First-principles theorist

At a fixed decision deadline, root choice is a best-arm identification problem: each legal candidate has an unknown expected continuation value, and each expensive hidden-rack/depth-2 evaluation is an observation. Uniform rollouts spend equally on clearly inferior and nearly tied actions. The target is low expected decision regret at fixed total native evaluations, not an accurate value estimate for every move.

### B. Adversarial critic

Adaptive elimination can discard the true best move early when common-random-number outcomes are noisy, skewed, or correlated across moves. Scrabble action values are not independent arms: the same rack and refill sequence affect several candidate moves. Any apparent gain could come from unequal compute, candidate-pool bias, repeated peeking, or a validation oracle that shares worlds with selection. Use the same candidate pool and exact call budget, paired worlds within rounds, independent heldout worlds, and a full-support reference; retain stress cases where the optimal move is eliminated early.

### C. Cross-domain researcher

Kaufmann and Koolen study game-tree search as sequential best-arm identification: deeper stochastic payoffs are summarized at the root, where a best-arm procedure allocates sampling to identify the optimal move. Their assumptions and guarantees do not automatically transfer to Mitsake's paired, correlated Scrabble rollout values. Lalitha et al. study fixed-budget best-arm identification with heterogeneous reward variance; SHAdaVar adapts allocation using conservative estimates of unknown arm variance. These sources motivate mechanisms, not expected Scrabble gains. No source code or data will be copied.

### D. Algorithm inventor

Candidate A: paired sequential halving over a frozen top-12 static-equity pool. In each round, all active moves receive the same fresh rack/evaluator worlds; eliminate the lower half by paired mean value, and allocate the remaining scalar-evaluation budget to survivors. Compare with uniform allocation over all 12 actions. Preserve the support and use independent validation worlds to measure selected-action regret against a full-pool reference.

Candidate B: heteroscedastic best-arm allocation. Allocate more next-round worlds to actions with high estimated variance and small mean gap to the leader, retaining a minimum sample floor. Compare against uniform allocation at equal calls. Its main risk is poor variance estimates and loss of common-world pairing.

Candidate C: anytime confidence-bound stopping. Stop evaluating when the leader's paired lower confidence bound exceeds every alternative's upper bound, otherwise spend the next fixed time slice on the most decision-relevant pair. Compare quality under a fixed wall-clock cap and report unfinished-root frequency. Its main risk is invalid confidence calibration under heavy-tailed game outcomes.

### E. Experimental scientist

Start with a frozen synthetic matrix suite that varies action gaps, heteroscedasticity, cross-action correlation, skew, and rare catastrophic replies. Fit no parameters to heldout cases. If the mechanism is sound, a separate preregistered Scrabble-root study should use fresh local roots, matched candidate pools, equal native scalar-evaluation budgets, and independent validation worlds. Root/game clusters, not individual rack samples, are the inferential units. Falsify the candidate if its paired regret does not improve under the primary heterogeneous/correlated stratum, if it harms the guard strata, or if call accounting differs.

### F. Performance engineer

Mitsake already exposes scalar and batched native depth-2 evaluators. Sequential allocation can be prototyped without production changes by calling the scalar evaluator only for active move/world pairs and counting every call. Log time and RSS separately; compare equal evaluator calls first, then equal wall time in a later study. Before any fixture, persist the frozen candidate pool and each round's active set and values before proceeding to the next round.

## Candidate comparison

| Candidate | Primary family | Evidence and expected information | Potential strength impact | Cost and uncertainty |
|---|---|---|---|---|
| A. Paired sequential halving | Compute allocation, sampling, and metareasoning | Directly tests whether compute spent on surviving actions reduces decision regret. Distinct from M746's failed proxy-medoid world compression. M748 suggests rank-support changes may be unnecessary when the current support already contains the best move. | Medium/high if fixed native budgets can be concentrated on the winning action without early-elimination harm. | Moderate; paired/correlated samples violate simple independent-arm assumptions, so stress testing is essential. |
| B. Variance-adaptive allocation | Compute allocation, sampling, and metareasoning | Targets heterogeneous action-value noise using a known best-arm mechanism; more model-dependent than A and may lose common-random-number benefits. | Medium, especially if rare high-variance replies dominate ranking error. | Moderate/high; accurate online variance estimates and matched budget accounting required. |
| C. Anytime confidence stopping | Compute allocation, sampling, and metareasoning | Could save time on easy roots and focus hard roots, but M748's rank mismatch warns that confidence must be calibrated to decision ranking. | Potentially high under a strict clock. | High; heavy tails and deadline behavior complicate valid stopping. |
| D. Fresh calibrated win-probability surface | Evaluation, utility, and learned value/policy models | M743's hypothesis remains untested after the registered collector crashed before analysis; a later one-call smoke succeeded but did not explain the intermittent failure. Quackle documents win-probability aggregation over simulated future positions. | High for score-dependent decisions if calibration generalizes across profiles and phases. | High data-collection cost; prior process failure and outcome-label leakage risk. |
| E. Rack posterior with calibrated abstention | Belief state, rack inference, and hidden-information modeling | M739 rejected one pooled action-choice model, not all rack posteriors; historic Bayesian Scrabble work reports benefit from conditioning opponent leaves on observed play. Existing Mitsake confidence/runtime concerns remain. | Potentially high in defensive bingo and endgame-sensitive positions. | High; fresh rack labels, profile calibration, and strict abstention gates required. |

## Selection

Select **A as M749**, primary family **Compute allocation, sampling, and metareasoning**. The mechanism is structurally distinct from M746's unsuccessful proxy-distance medoids: it allocates the same exact native evaluation budget across root actions by successive elimination, rather than compressing hidden worlds before evaluation. M748's one-root observation provides a concrete motivation to test decision-focused compute allocation while avoiding another root-support experiment. First register a seed-free synthetic test with correlation and heteroscedasticity guard strata; no M748 matrices, values, root, racks, or random streams may be reused. Compute-family streak becomes 1.

## External research transfer and provenance

- Kaufmann and Koolen, “Monte-Carlo Tree Search by Best Arm Identification,” NeurIPS 2017: the paper treats stochastic game-tree action selection as best-arm identification, compresses deeper tree uncertainty into root confidence intervals, and reports comparisons with elimination baselines. Transfer the root action-allocation framing only; Mitsake's paired Scrabble outcomes are correlated, and the paper's guarantees are not presumed to apply. [Proceedings page](https://proceedings.neurips.cc/paper_files/paper/2017/hash/a6d259bfbfa2062843ef543e21d7ec8e-Abstract.html).
- Lalitha et al., “Fixed-Budget Best-Arm Identification with Heterogeneous Reward Variances,” UAI/PMLR 2023: SHVar and SHAdaVar allocate nonuniform pulls, with SHAdaVar greedily adapting from conservative unknown-variance estimates. Keep this as a competing mechanism, not part of the first treatment. [PMLR paper](https://proceedings.mlr.press/v216/lalitha23a.html).
- Kaufmann and Koolen source paper license/code have not been imported; no code or dataset is copied. The M749 prototype will be original code and preserve paper attribution.
- For context on the independent Evaluation candidate, Quackle's public explanation describes averaging a win-probability lookup over simulated future positions; it is a historical implementation note, not evidence about Mitsake. [Quackle AI description](https://people.csail.mit.edu/jasonkb/quackle/doc/how_quackle_plays_scrabble.html).

No benchmark seeds, champion defaults, EX-182 thresholds, or promotion procedures change. Next fresh Macondo seed remains 20297180.
