# Cross-domain transfer protocol

Use this for any technique imported from chess, Go, poker, bridge, backgammon,
stratego, trading-card games, operations research, Bayesian inference,
information theory, decision theory, numerical analysis, combinatorial
optimization, computational linguistics, reinforcement learning, high-performance
computing, or automated algorithm design.

## Procedure

1. **Fix the Scrabble bottleneck from evidence** (a measured failure mode or
   uncertainty, not "the engine feels weak").
2. **Pick a source technique** from a primary paper/source or maintained
   implementation; record citation, date/version, and what was verified.
3. **Fill all 10 transfer fields** (below). Do not omit invalidating
   differences; if the answer is "none", check again for hidden assumptions.
4. **Reject superficial analogies** when the source's mechanism depends on a
   property Scrabble lacks (perfect information, deterministic transitions,
   stationary opponent, cheap exact oracle, binary win/loss, i.i.d. samples,
   etc.).
5. **Design the cheapest falsification first**: a local, bounded, outcome-blind
   test that could fail. Only then consider a registered screen/confirmation.
6. **Record** the verified source, adaptation, and evaluated-in experiment IDs in
   `transfer_library.jsonl`; use `discovery_tools.py transfer-search` for
   retrieval. Keep old failures and reopening conditions.

## The 10 fields

| Field | Required content |
| --- | --- |
| `original_problem` | What decision/search/inference problem the source solves |
| `underlying_structure` | Mathematical/computational object that makes it work |
| `why_it_works_there` | Mechanism and assumptions producing the source benefit |
| `scrabble_analog` | The structurally analogous object in Mitsake Scrabble |
| `invalidating_differences` | Differences that may break the analogy and why |
| `proposed_adaptation` | Minimal scoped adaptation, not a port of unrelated code |
| `expected_benefit` | Measurable decision/strength effect and target metric |
| `failure_modes` | Real failure modes, overfitting, leakage, cost, correctness |
| `cheapest_falsification` | Cheapest test that can reject the adaptation |
| `evidence_for_investment` | Evidence threshold required before larger spend |

## Domain prompts (not an exhaustive list)

- **Perfect-information games (chess/Go/checkers):** alpha-beta, transposition
  tables, proof-number/DFPN, quiescence, move ordering, endgame tablebases.
  Valid mainly in bag-empty/small-hidden-state subgames; do not import
  perfect-information assumptions into hidden-rack play.
- **Imperfect-information games (poker/bridge/mahjong/Stratego):** information
  sets, CFR/regret minimization, opponent modeling, belief tracking, subgame
  solving, distributional/risk-aware play, level-k reasoning. Check whether
  action abstraction/state size makes direct transfer impossible.
- **Operations research / simulation:** ranking and selection, OCBA,
  indifference-zone procedures, common random numbers, variance reduction,
  stochastic shortest paths, multi-armed bandits, optimal stopping.
- **Statistics / Bayesian inference:** hierarchical models, posterior predictive
  checks, calibration (Brier/log score), sequential tests, value of information,
  Bayesian optimization, experimental design.
- **Decision theory / information theory:** EVSI, CVaR/utility, POMDP belief
  states, information gain, channel capacity analogies, sequential decision
  policies.
- **RL / search / optimization:** MCTS, UCT/UCB, policy improvement, self-play,
  evolutionary search, cross-entropy method, program synthesis, differentiable
  search (only if compute/latency feasible).
- **HPC / systems:** batched simulation, memoization, incremental caching,
  parallel scheduling, cache-aware moves; only valuable if it changes decisions
  under the clock.

## Worked mini-examples

**Valid adaptation (imperfect-information):** Determinized MCTS in a game with
hidden information. The structural object is public-information-set search with
world sampling. Scrabble analog: root action selection over public-consistent
worlds. Adaptation: aggregate action values across worlds at the information set
(do not take per-world argmax). Invalidating difference: strategy fusion/
non-locality and correlated worlds. Falsification: compare clairvoyant-per-world
vs single-public-action value on small exact fixtures and check value gap.

**Superficial analogy (reject):** "Chess engines use alpha-beta, so use
alpha-beta between our rack choice and opponent reply." Scrabble's opponent rack
is hidden and turn draws are stochastic; alpha-beta assumes a known visible state
and deterministic minimax turn order. Only bounded public/endgame subproblems
qualify; reformulate as belief-state search first.

**Valid adaptation (statistics, with caveat):** Common random numbers reduce
variance of paired differences. Invalidating difference: after different root
actions, later states and reachable hidden worlds diverge; pairing may only
replay fixed root outcomes, and lower variance does not remove utility/model
bias. Falsification: equal-work paired vs independent sampling on frozen roots,
checking action regret as well as variance.
