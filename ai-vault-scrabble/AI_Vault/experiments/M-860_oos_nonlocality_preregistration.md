# M860 preregistration: targeted online outcome sampling on nonlocality

**Primary family:** Search structure and imperfect-information planning (first substantive Search-family experiment after M859 Compute). **Status:** seed-free Tier 1 synthetic mechanism experiment; implementation pending. No Scrabble games, NWL23, Macondo, official seeds, or production paths.

## Hypothesis

In a finite zero-sum extensive-form game where the value of a hidden-state branch outside the currently reached information set changes the equilibrium policy inside that information set, root-start Online Outcome Sampling (OOS) with target-biased samples and nonzero untargeted exploration will recover the full-game equilibrium more accurately than an otherwise identical untargeted outcome-sampling MCCFR control at the same terminal-trajectory budget. A solver that optimizes only the current local subgame will return the wrong policy.

The mechanism is counterfactual-regret updating across the full game tree with online targeting, not shared UCB statistics (M838/M855) and not one-step value-of-computation allocation (M859). This test does not claim that Scrabble rollouts form a useful two-player zero-sum extensive-form abstraction.

## Frozen finite game

Chance selects `OUTSIDE` with probability 2/3 and `INSIDE` with probability 1/3. Player 0 cannot distinguish these chance outcomes and chooses `L` or `R` at one information set.

- `OUTSIDE`: the game ends. Player 0 utility is 1 after `L` and 0 after `R`.
- `INSIDE`: Player 1 knows the game is inside, but does not observe Player 0's `L/R` choice. The two resulting histories form Player 1 information set `I`. Player 1 chooses `l` or `r`.
- Inside payoff to Player 0: `u0(L,l)=3`, `u0(L,r)=0`, `u0(R,l)=0`, `u0(R,r)=3`. Player 1 utility is `-u0` at every terminal history.

All actions are available at each node in an information set; players have perfect recall. `I` is the target current information set for OOS. The target event has prior reach 1/3. Target sampling uses 1/2 of trajectories, while the other 1/2 are sampled from the full root policy; thus every terminal history remains reachable.

Exact full-game Nash solution, derived before implementation: Player 0 chooses `L` with probability 1/2; Player 1 chooses `l` at `I` with probability 1/6; game value to Player 0 is 5/6. A local-only solve of the inside 2x2 matrix chooses `l` with probability 1/2. Pairing that local strategy with Player 0's equilibrium `L` probability 1/2 has full-game exploitability 1/3. Exact oracle code must independently enumerate behavioral strategies and best responses rather than import OOS/CFR treatment code.

## Treatment, comparator, and budget

- **Treatment:** reimplement Algorithm 1 from Lanctot, Lisý & Bowling (2015) as online outcome sampling counterfactual regret minimization. Start each trajectory at the full game root; incrementally add an information set on first visit and use the frozen uniform default playout for the remaining tail; use regret matching and average-strategy accumulation; alternate the updating player. With probability `delta=0.5`, sample conditionally toward target information set `I` (IST); otherwise sample from the full game. Keep the paper's nonzero support/exploration safeguards. Apply the registered importance/sample-reach weights. Do not copy source code.
- **Comparator:** the same implementation with `delta=0` (untargeted outcome-sampling MCCFR), using the same game, exploration settings, streams, and trajectory budgets.
- **Diagnostic baseline:** exact local minimax on only the inside payoff matrix, combined with the exact full-game Player 0 equilibrium strategy. Its target policy is `p(l)=1/2`, and its exact full-game exploitability is 1/3.
- **Budgets per independent stream and arm:** 1,024; 4,096; and 16,384 terminal trajectories. Each trajectory has exactly one terminal payoff sample; the two-player update schedule alternates and is identical across arms. No tuning across parameter variants.
- **Streams:** 16 preregistered deterministic streams (`8600001` through `8600016`), paired between treatment and comparator. These are toy-algorithm PRNG streams only, not benchmark or Scrabble-game seeds.
- **Resource cap:** 30 seconds parent wall for focused checks plus the one frozen runner. Stop immediately on source/hash mismatch, malformed weights, missing progress/output, or timeout; no retry on the same streams.

## Metrics and gates

Primary metric is exact full-game exploitability of each returned *average behavioral strategy*, computed by the independent exact best-response oracle. Also report `abs(p0(L)-1/2)`, `abs(p1(l)-1/6)`, target-I visit counts, missing/unsupported information sets, max importance weight, and runtime.

Mechanism pass requires all of the following:

1. Exact oracle returns value 5/6, `p0(L)=1/2`, `p1(l)=1/6`, and local-only exploitability exactly 1/3.
2. Every sampled trajectory has positive registered mixture probability, probabilities normalize, and all target/untargeted sampling weights match an independent enumerator on every terminal history.
3. At 16,384 trajectories, OOS exploitability is <=0.05 in at least 12/16 streams and median target-policy error is <=0.05.
4. At 4,096 trajectories, the paired mean exploitability reduction versus delta=0 is at least 0.05 and its one-sided 95% paired bootstrap lower bound is above zero. Bootstrap resamples the 16 paired PRNG streams, with 20,000 replicates and frozen seed 86008600.
5. Exact full-tree CFR oracle and treatment agree on the specified terminal payoffs/zero-sum invariant; no information-state key contains hidden chance state or Player 0's unobserved action at Player 1's target node.

Any oracle mismatch, target-key leakage, zero-probability terminal under the mixture, failed budget/cap, or failed numerical gate is a Tier-1 fail or implementation/resource stop per cause. A pass validates this finite mechanism only. Do not port it to Scrabble or claim player-strength gain.

## Prior art and transfer boundary

- **Lanctot, Lisý & Bowling (AAMAS 2015)**, https://www.mlanctot.info/files/papers/aamas15-iioos.pdf: outcome-sampled counterfactual regret, incremental tree building, target-biased sampling mixed with untargeted sampling, information-set/public-state targeting, and importance-weighted updates. It proves consistency for finite two-player zero-sum games under its support assumptions. The paper evaluates Goofspiel, Liar's Dice, and poker; it reports domain-dependent performance, including an OOS disadvantage to ISMCTS under default parameters in poker. This M860 game is a small parameterized nonlocality witness, not a reproduction of those full benchmarks.
- **OpenSpiel OOS**, `google-deepmind/open_spiel` HEAD `4956843d7375e29a4c986425c66f897d7ac15340`, inspected 2026-11-22 at `open_spiel/algorithms/oos.h`: implementation supports information-state and public-state targeting and exposes target-biasing, regret, and strategy tables. It warns that targeted searches may fail to reach the requested information state and fall back uniformly. The implementation is a source reference only; no code copied.
- **M838** is a different hidden-action strategy-fusion witness. M860 does not reuse its game, results, source fixture, or RNG streams. **M855** had no repeated future own-information keys in its 8-root sample; M860 instead tests whether full-root counterfactual regret can handle external-history influence even when a local-subgame strategy is exploitable.

Any later Scrabble transfer must separately demonstrate that the finite sampled action supports are legal in each hidden rack, preserve perfect recall/observation boundaries, model opponent actions with adequate fidelity, and beat a compute-matched baseline on fresh reachable states. Current M796 host and M815 NWL23 cloud-rights restrictions remain.

## Freeze-first procedure

Implement only isolated M860 algorithm/oracle/test/runner files. Freeze the preregistration, this document, implementation, independent oracle, tests, exact command, interpreter, and hashes before any fixture execution. Then run the focused checks and one runner once under the 30-second parent cap. Preserve negative results and do not revise gates after observing outcomes.
