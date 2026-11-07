---
title: M-248 Monte Carlo antithetic sampling survey
agent_load: optional
---

# M-248 — Antithetic variates for Scrabble rollout rack samples

Date: 2026-10-31. Purpose: select a new rung-13 mechanism after EX-238's four-worker independent rollout batches reduced cap hits but did not clear `macondo-simming`.

## Source

Veness, Lanctot, and Bowling, [“Variance Reduction in Monte-Carlo Tree Search,” NeurIPS 2011](https://proceedings.neurips.cc/paper/2011/file/d736bb10d83a904aefc1d6ce93dc54b8-Paper.pdf), examine control variates, common random numbers, and antithetic variates. The paper explains that antithetic sampling preserves unbiasedness when each member of a deliberately negatively correlated pair retains the target marginal distribution. Across Pig and Can't Stop, antithetic variates produced measurable gains, though less than common random numbers/control variates; in Dominion, no tested antithetic mapping substantially reduced variance. The authors emphasize domain-specific coupling and warn against assuming a useful negative correlation. These are single-agent stochastic test domains, not Scrabble-strength evidence.

## Relevance and exclusions

- Depth-2 trials choose among root candidates from only eight rollout values per candidate. A lower-variance estimate at that same trial count could reduce noisy root choices without changing the evaluator or spending more time.
- EX-220's paired complete rollout worlds tested common random numbers across candidates and was crushed. EX-239 does **not** share a world between different root candidates. It pairs two independently evaluated opponent racks *within one candidate* by sampling them without replacement, creating negative association in tile counts; each rack still has the uniform marginal over seven-tile subsets.
- The residual refill/draw order is shuffled independently for each member from that member's correct remaining bag. This keeps both rollout marginals uniform and avoids introducing a shared-world or reply-selection intervention.
- No claim is made that Scrabble return is monotonic in any tile ranking. The paired outcome covariance is measured as a diagnostic; a nonnegative covariance is evidence against the mechanism's intended variance reduction.

## Package selected

EX-239 adds an opt-in antithetic rack-pair sampler for the unchanged EX-182 serial court. For each candidate, four pairs consume exactly eight requested trials. In a pair, draw rack A uniformly from the unseen tile pool, then rack B uniformly from that pool with A removed. Unconditionally, B is also uniform over all seven-tile subsets by symmetry, while rack inclusion indicators are negatively associated within the pair. For each rack separately, construct the residual bag and independently shuffle the future draw order. Keep the current rollout, payoff, candidate-ranking, clock, and terminal behavior unchanged; average all eight values as before. Record covariance/correlation of paired trial outcomes for diagnosis.

This is an original sampling adaptation, not copied source. No code, data, or game tables are copied. Keep the feature default-off unless held-out panel evidence clears the preregistered bar.

## Next

Seeds `20264356`–`20264375` and hasty guardrail `20264376`–`20264380` were added to `docs/plan/benchmark-seeds.md` before EX-239 preregistration. See [`EX-239_antithetic_rack_pairs_preregistration.md`](EX-239_antithetic_rack_pairs_preregistration.md).
