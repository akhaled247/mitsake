# M717 preregistration: Box Thirding over broad Scrabble action support

**Date:** 2026-11-17. **Primary family:** Compute allocation, sampling, and metareasoning (streak 1 after M716 Evaluation). **Secondary family:** Root candidate generation and action support. **Class:** local fixed-support simple-regret diagnostic; no playing-strength claim.

## Hypothesis and mechanism

Given a frozen support of 64 high-quality legal plays and only 32 native fixed-world evaluations, the Box Thirding (B3) allocation will choose lower-regret actions than a compute-matched one-sample evaluation of the 32 highest-equity plays. B3's hierarchical lift/shift/discard mechanism can spend repeat calls on promising actions while deferring uncertain actions and continuing to introduce candidates from the full support. This may trade off deeper estimation against wider screening. The prediction is lower mean regret by at least 0.5 points/root on fresh eligible Random-vs-Greedy roots.

This is a transfer test, not an application of B3's theorem. Hwang & Park analyze independent 1-sub-Gaussian arm rewards in a data-poor regime. Here the 32-pull discovery budget is less than the 64-arm support. To preserve the source algorithm's per-arm sampling assumptions, B3 and the primary uniform control use independent, arm-specific opponent-rack/evaluator streams; common-random-number allocation is a secondary control only. No guarantee is assumed to transfer to Scrabble.

## Frozen arms and treatment

For each eligible root, enumerate legal plays and freeze the first 64 unique actions from native `equity_score_union` ranking, requiring exact Python/Rust order parity. This support is the estimand; moves below rank 64 are outside scope. Let N=64.

Treatment is an independent Python implementation of the paper's data-poor B3 Algorithm 2, with fixed r0 equal to the positive solution of `r0 + r0**1.5 = 4` (approximately 1.728), not tuned on Scrabble outcomes. Use one native depth-2 fixed-world call as one arm pull. Randomly permute arm introduction order from the treatment RNG stream. Each arm has an independent deterministic world/evaluator stream, so its per-arm rewards are iid draws from that arm's public-consistent rack-world distribution. On a full triple, rank by current sample means with ties by frozen action index; LIFT the maximum, adding `ceil(r0**level)` samples, SHIFT the median to the next deferment box without new calls, and DISCARD the minimum. Follow the paper's top-down sweep and base-level replenishment exactly; stop at exactly 32 calls. Return the highest-level Box(L,0) arm with maximum accumulated sample mean. No Appendix A data-rich update is needed because the budget 32 is strictly below N=64. No B3 formula or branch may be altered after any M717 root value is computed.

Primary control is **equity-top-32 independent uniform**: evaluate each of the first 32 actions in the same top-64 support once, with independent arm-specific world/evaluator streams, and select the largest observed value (ties by frozen index). Both decision methods consume exactly 32 native calls/root. A **paired-world uniform** secondary control evaluates the first 32 actions once each on one shared world, measuring the effect of CRN separately from B3 allocation. Static equity-top-1 is also reported as a zero-extra-call descriptive comparator only; it is not part of the equal-compute primary contrast.

The independent reference evaluates all 64 support actions on 32 fresh common opponent-rack worlds/action with the frozen `native_diagnostic_depth2_trial_value`, for 2,048 calls/root. Reference world and evaluator RNG domains must be disjoint from both discovery arms and from prior M714-M716 streams. Simple regret is the best reference mean on the 64-action support minus the selected action's reference mean.

## Fresh cohort and budgets

- Fresh local source frame: **7170201-7170500**. Generate NWL23 RandomAgent-vs-GreedyAgent games with seat/profile assignment by seed parity; take the first eligible root per completed source game in ascending seed order.
- Root eligibility: turn 8-40; bag 1-80; acting rack size 7; opponent rack nonempty; at least 64 legal plays; public tile conservation passes. Freeze 20 roots, with a minimum of 16 required for inference. No replacement, extension, or criteria changes after reserved seed use.
- Per root: exactly 32 treatment calls, 32 control calls, and 2,048 independent reference calls; root wall cap 180s. Split wall cap 14,400s. Stop on any cap, integrity, native parity, or schema failure; no outcome analysis on partial roots.
- Tier1 and seed-free feasibility must verify the exact Appendix A state transitions, pull schedule, call conservation, valid recommendation at every interruption point, tie determinism, full candidate exposure/reintroduction, paired-world construction, disjoint RNG domains, physical tile multiset, Python/Rust support parity, board immutability, fixed-world repeatability, and serialization of the final row. Freeze all code, venv, native binary, lexicon, collector, analyzer, and preregistration before reserving seeds.

## Metrics and decision rules

Primary contrast is **B3 regret minus equity-top-32-independent-uniform regret**, paired by root and evaluated against the same independent 64-action reference. Advance the allocator to a larger fresh-root or competitive decision test only if at least 16 roots complete, mean contrast <= -0.5 points/root, and a 10,000-replicate root bootstrap 95% upper endpoint is below zero, with all call, provenance, and integrity gates passing. Evidence against requires at least 16 roots and a bootstrap lower endpoint above zero. Otherwise classify as inconclusive. Use bootstrap RNG seed **7170001**. Report both primary regret distributions, paired contrast/interval, secondary paired-uniform results, reference oracle matches, selected action ranks, action exposure and pull counts, per-root profile/seat strata, runtime, and exact calls. Static equity-top-1 is secondary descriptive only.

The independent finite reference is not a full-legal or game-theoretic oracle. No result establishes game strength or authorizes production/default/champion/EX-182 changes. Any later competitive test requires fresh Macondo seeds and the authoritative equal-compute panel and champion gates.

## Prior work and external transfer

Prior-work audit: M377's paired sequential halving outperformed independent uniform on its evaluated low-bag roots; M412's paired knowledge-gradient allocation failed adversely; M713's pilot covariance-sign gate selected ordinary pairing on all 20 heldout roots and added no value over it. M717 does not reuse their roots, values, thresholds, or code to tune B3. Its transfer question is whether B3's hierarchical lift/defer/discard algorithm can find strong actions when the root support is larger than the call budget.

Primary source: Hwang & Park, *Box Thirding: Anytime Best Arm Identification under Insufficient Sampling*, ICML 2026, [PMLR paper](https://proceedings.mlr.press/v306/hwang26c.html), [full paper](https://arxiv.org/html/2602.18186). Mechanism: boxes indexed by evidence level and deferment count; on a full triple, lift best with additional samples, shift median without sampling, discard weakest; a top-down sweep and arm replenishment maintain an anytime candidate. Their independent-arm data-poor setting is relevant to T=32, N=64; the supplementary non-data-poor appendix is not used. Original evaluation used caption ratings and synthetic reward noise, not Scrabble. B3's independent streams preserve its sampling assumptions; paired uniform is a separate descriptive control. B3 may sacrifice too much breadth/accuracy under the frozen 32-call budget. No source code is copied; implementation must follow the published pseudocode and be independently tested.

## Seed and promotion boundary

No seed reservation or cohort collection until preregistration, source audit, Tier1, seed-free runtime, and implementation freeze are complete. M716/M715/M714 heldout roots, values, and streams are forbidden inputs. No production/default/champion/EX-182 change.
