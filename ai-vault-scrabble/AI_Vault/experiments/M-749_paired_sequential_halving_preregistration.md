# M749 preregistration: paired sequential halving for root action evaluation

**Date:** 2026-11-20. **Primary family:** Compute allocation, sampling, and metareasoning (family streak 1). **Secondary:** Search structure. **Stage:** seed-free synthetic mechanism study; no playing-strength or Macondo claim.

## Hypothesis and mechanism

Under a fixed number of expensive root action-value evaluations, paired sequential halving will reduce selected-action regret versus equal uniform allocation when candidate actions have correlated outcomes and heterogeneous reward variance. Its mechanism is staged elimination: all active actions receive the same fresh worlds in a stage, clearly inferior actions are removed, and the remaining budget is spent resolving the survivors. This differs from M746's failed proxy-distance medoid selection, which compressed hidden worlds before evaluation.

Falsify the hypothesis if the preregistered improvement gate fails in either the correlated-Gaussian or heteroscedastic stratum, if the rare-catastrophe guard signals harm, or if evaluation counts differ. A result on synthetic matrices alone cannot establish that Scrabble values follow these distributions.

## Frozen treatment and control

- Twelve fixed candidate actions with generated true means. The best action has mean 0; the remaining means are strictly lower with exponential gaps of scale 0.35.
- **Control:** evaluate every action on 16 common worlds, then select the highest sample mean (192 action/world evaluations).
- **Treatment:** sequential halving with active counts 12, 6, 3, 2, 1. Allocate 4, 8, 16, and 24 fresh common worlds to each active action in successive stages. Keep `ceil(n/2)` actions by cumulative sample mean, breaking ties by lower action index. Total is also 192 action/world evaluations. No value from an eliminated action is sampled again.
- Each case uses one frozen 52-world-by-12-action response tensor. Treatment and control access the same underlying tensor and spend exactly 192 entries each. Validation uses analytical generator means, not any sampled response used for selection.
- For case `i` in `0..239`, initialize `Generator(PCG64(SeedSequence([7490001, i])))`. Draw 11 independent `Exponential(scale=0.35)` gaps and set action means to `[0, -cumsum(gaps)]`.
- Stratum 1 (`i < 80`): each world/action reward is its action mean plus `sqrt(0.8)*z_shared + sqrt(0.2)*z_action`, with fresh independent standard-normal factors per world.
- Stratum 2 (`80 <= i < 160`): draw each action's standard deviation as `LogNormal(mean=-0.25, sigma=0.65)`; reward noise is `sigma[action] * (sqrt(0.4)*z_shared + sqrt(0.6)*z_action)`.
- Stratum 3 (`i >= 160`): reward is action mean plus independent `Normal(0, 0.7)` noise and an independent `-15` loss with probability `0.02`. Exact reference means include the loss expectation `-0.3` for every action.
- Draw one complete `52 x 12` tensor per case after its means/variances. Treatment uses world-index blocks `[0:4]`, `[4:12]`, `[12:28]`, `[28:52]` across its successive stages; control uses worlds `[0:16]` for all actions. Treatment accumulates all observations obtained by an active action before ranking it for elimination. The treatment/control samples share the fixed tensor; no generator parameters are estimated from outcomes.

## Evaluation and gates

- Primary outcome: per-case selected-action regret against the exact generator mean; paired delta is treatment minus control.
- Report stratum mean regrets, paired mean delta, 95% paired case-bootstrap interval (10,000 resamples; PCG64 SeedSequence `[7490101, stratum_index]`), wins/ties/losses, selected action, exact logical evaluation count, wall time, and peak working set.
- Advancement requires both correlated-Gaussian and heteroscedastic strata to have paired mean regret delta `<= -0.05` and bootstrap upper bound `< 0`. Rare-catastrophe harm is signaled only if mean delta `>= +0.10` and the bootstrap lower bound `> 0`. Failing any advancement criterion rejects this implementation; the guard is not a substitute for improvement.
- Tier 1 verifies deterministic generation, finite values, exact 192-call equality, common-world use within each stage, no repeated action/world observation, and correct elimination/budget totals. Any failure stops before the suite and closes the implementation; no code changes after opening suite data.
- Suite cap: 600 seconds and 1 GiB peak working set. One runner invocation only. No reruns, case replacement, threshold changes, or tuning on the 240 opened cases.

## Data separation, scope, and route

This experiment uses no Scrabble board, hidden rack, M748 matrix/root/world, Macondo seed, benchmark trace, or production evaluator. Synthetic outcomes are generated from the fixed registered distributions. Every case is development evidence for the mechanism only; no separate confirmation set exists here. If the synthetic gate passes, a new preregistration is required for fresh legal Scrabble roots, with durable pre-selection/pre-elimination snapshots and an independent root-level confirmation set. If it fails, do not repeat sequential halving with a changed constant on the same cases.

No champion, production default, EX-182 court, benchmark definition, Macondo seed list, or promotion gate changes.

## External research transfer

Kaufmann and Koolen, “Monte-Carlo Tree Search by Best Arm Identification,” NeurIPS 2017, frame stochastic game-tree root choice as best-arm identification and apply root-level allocation procedures after summarizing deeper payoff uncertainty. Transfer the decision framing; their assumptions and guarantees are not claimed for paired/correlated Scrabble values. [Proceedings page](https://proceedings.neurips.cc/paper_files/paper/2017/hash/a6d259bfbfa2062843ef543e21d7ec8e-Abstract.html).

Lalitha et al., “Fixed-Budget Best-Arm Identification with Heterogeneous Reward Variances,” UAI/PMLR 2023, propose SHVar and SHAdaVar, which allocate nonuniform pulls using known or conservatively estimated variances. This motivates the heteroscedastic stratum and a later competing candidate; the registered M749 treatment remains ordinary paired sequential halving. [PMLR page](https://proceedings.mlr.press/v216/lalitha23a.html).
