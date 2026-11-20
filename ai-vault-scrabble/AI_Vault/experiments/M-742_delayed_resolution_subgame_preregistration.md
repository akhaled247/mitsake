# M742 preregistration: sampled hidden-history subgame compilation

**Date:** 2026-11-19. **Primary family:** Search structure and endgame solving (streak advances from 1 to 2). **Secondary:** correctness and runtime infrastructure. **Class:** algorithm feasibility and mechanism isolation; no direct strength claim in this registration.

## Question and hypothesis

Can Mitsake compile a small sampled Scrabble continuation into a shared-information-set extensive-form subgame and solve it exactly within a bounded online budget, while avoiding the strategy-fusion error in a hidden-world counterexample?

**Hypothesis:** An explicit scenario-trie compiler keyed by perfect-recall player information states, followed by a zero-sum subgame solver, preserves the exact game value and legal policy constraints on small finite fixtures and can process a bounded legal Scrabble fixture within 6,000 ms and 512 MiB after fixture construction is excluded from the timed algorithm interval.

This does not predict that the method improves Mitsake's general strength. That requires a separate fresh paired Macondo preregistration after feasibility passes.

## Structural delta and prior evidence

M718 only tested a small shared-action payoff matrix and Scrabble information-key functions. Its probe timed out while fixture discovery, cold startup, move generation, and native diagnostic calls shared one six-second cap; it did not construct or solve a sampled subgame. M742 will implement the missing algorithmic path: sample and advance histories, compile information-set nodes and per-world action support, defer leaf evaluation to a fixed horizon, and solve the compiled subgame. It will not use M718's matrix helper as the subgame compiler, M699's exact normalized-belief DAG, EX-241 MCCFR, or EX-242 UCB visit pooling.

The transferred idea is EPIMC's sampled-history subgame growth and deferred perfect-information evaluation. The source paper's evaluation across five OpenSpiel games is not evidence of Scrabble performance. Its minimal algorithmic claim is only that a solver without strategy fusion can exploit the compiled subgame; M742 tests implementation correctness and bounded feasibility, not the source paper's competitive claims.

## Frozen arms and algorithm

- **Treatment:** A scenario-trie subgame compiler. A node key includes acting player, public action/history state, that player's rack/private observation, and remaining horizon. It excludes other players' racks and ordered bag. The node stores sampled-world membership and legal-action support. Each sampled history advances one action at a time until the frozen depth or terminal state. Leaf utility is evaluated only at that boundary. The compiled zero-sum game is solved using a solver whose independent primal/dual values are checked against the existing M555 LP primitive and exhaustive support enumeration on tiny fixtures.
- **Diagnostic control:** Per-world perfect-information resolution at the same horizon, used only on the registered strategy-fusion fixture to confirm the reversal. It is not a competitive control.
- **No UCB, MCCFR, rollout-statistic pooling, or approximate action-support fallback.** If the compiled game exceeds the exact solver's frozen node/action caps, report infeasible.

## Tier 1: exact solver and information-set correctness

Use three deterministic synthetic extensive-form fixtures, with no game seeds or outcome data:

1. The M718 hidden-world strategy-fusion counterexample, independently solved by mixed-strategy matrix LP: treatment value 0 and PLAY; perfect-information control chooses SAFE at -0.6.
2. A private-observation split fixture: changing the acting player's rack creates separate information-set nodes and the registered exact value is recovered.
3. An action-support fixture: an action absent in one world cannot be selected in that world; the compiled policy remains legal and agrees with exhaustive policy enumeration.

Also run 100 deterministic small two-player zero-sum extensive-form trees (PCG64 seed 74201; at most 3 actions/player, 2 chance outcomes/decision, 4 decision layers, 64 terminal leaves). For each tree compare treatment value and both players' exploitability against an independent sequence-form LP implementation; maximum absolute value error and exploitability must each be <=1e-8. Confirm both LP formulations' duality gaps <=1e-8. The random trees are solver diagnostics only and are not Scrabble data.

Reject on any information-key leak, illegal policy edge, payoff/parity mismatch, exploitability failure, nonfinite result, or nondeterministic fixture output.

## Tier 2: bounded Scrabble feasibility

Construct once, then hash and freeze, a deterministic NWL23 midgame fixture with public board/history, own rack, unseen-tile counts, and at least two physically consistent hidden worlds. Fixture construction is outside the timed compiler interval and must finish before the solver is invoked; no move value, selected action, regret, hidden-world outcome, or strategic comparison may be persisted. The fixture must include at least two legal root plays and an opponent decision after each root play. The hidden worlds must agree on each actor's information state whenever they are grouped and must differ in at least one hidden rack or bag order.

Run the compiler and exact solve once on this frozen fixture, under a parent-enforced 6,000 ms wall cap and 512 MiB RSS cap. Persist only fixture hash, world count, root candidate count, information-set/node/edge counts, action-support counts, solver dimensions, legal-action and tile-conservation booleans, elapsed time, and peak RSS. No selected move, payoff vector, policy probabilities, regret, or root-action ranking is written. Any cap, invariant failure, or unsupported game-tree shape is `FAIL_FEASIBILITY`; no replacement fixture or raised budget is allowed.

The measured interval begins immediately before the first sampled-world traversal by the compiler and ends when the solver returns. Fixture parsing/loading and lexicon initialization are reported separately and are not used to excuse an overrun in the measured algorithm interval. The parent still caps the entire process at 20 seconds to prevent uncontrolled execution.

## Falsification and continuation

- Tier 1 falsifies the implementation hypothesis on any exact value, information partition, action legality, or exploitability mismatch.
- Tier 2 falsifies the registered feasibility claim on any cap or invariant failure.
- Passing both tiers establishes only a correct bounded prototype and one-fixture feasibility result. It does not establish strategic value or strength.
- If feasible, next register a separate fresh-seed, paired competitive comparison against the frozen champion and an appropriate Macondo opponent. Equalize total decision time, include both seats, retain all promotion floors, and use disjoint exploration and confirmation data. Do not infer strength from Tier 1/2.
- If infeasible, retire this implementation path and use the result to identify whether expansion, information-set splitting, or the exact solver is limiting. No unchanged retry.

## Data and authority

No Macondo seed is reserved or consumed. M718's fixture seed 7180001 and EX-241/EX-242/M699 outcomes are not inputs or tuning targets. Next fresh Macondo seed remains 20297080. No promotion court, threshold, champion, default, or production route changes. Existing official gates remain authoritative for any later strength or adoption claim.

## External sources and provenance

- Arjonilla, Saffidine & Cazenave, [*Perfect Information Monte Carlo with Postponing Reasoning*](https://arxiv.org/abs/2408.02380), arXiv:2408.02380v1 (2024). Transfer: sampled histories grow a shared subgame to a fixed depth before a non-strategy-fusing solver evaluates it. Assumptions: the sampled hidden-state distribution is representative; the subgame solver respects information states; deeper growth trades bias against sample/solve cost. Original evaluation: five OpenSpiel games. Smallest M742 test: exact synthetic tree parity then a frozen bounded Scrabble fixture. No code copied; the paper is CC BY-SA 4.0.
- Google DeepMind, [OpenSpiel API reference](https://openspiel.readthedocs.io/en/stable/api_reference.html), accessed 2026-11-19. Transfer: separate perfect-recall information state from observation and provide state-consistent resampling semantics. This is API documentation, not evidence of Scrabble strength. No code copied.
- M555's validated independent row/column LP implementation at `mitsake/scripts/m555_zero_sum_subgame_solver.py` may be used as an oracle only; its prior exact matrix and random-matrix validation is not a tree-solver validation. No historical M555 behavioral prompt is active.

## Reproduction and freeze

Implementation and fixture hashes must be recorded in `M-742_implementation_freeze.json` before Tier 1/2 execution. Run focused tests from `mitsake/` using `.venv/Scripts/python.exe -m pytest <registered-test-path> -q`, then the frozen M742 Tier-1 and Tier-2 module commands. Do not invoke any Macondo panel command under this registration.
