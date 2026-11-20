# M742 preselection audit 02: implementation delta and transfer conditions

**Date:** 2026-11-19. **Status:** selection retained; preregistration still pending. No implementation or seed use.

## Audit findings

M718's `delayed_resolution_pure_value` is a narrow matrix oracle: it averages world payoffs, then gives the opponent one shared pure action. It does not construct a sampled extensive-form subgame, represent action availability by information set, sample histories, or solve a general subgame. Its Scrabble probe did not call that oracle at all; it generated a random game and legal moves, made two hidden-rack determinizations, invoked the existing native depth-2 diagnostic, and discarded the values. The 6-second timeout covered cold process startup, lexicon/game creation, trajectory search, move generation, and native calls, so the responsible component is unknown. Do not rerun it unchanged.

M699 is distinct in objective but constrains this design: its exact normalized-belief DAG memoizes full physical states and public-observation groups with exact probabilities, while fixing opponent play to Greedy. Its development control hit a 60-second cap before a paired cohort result. Reusing its `Fraction` belief expansion, M675 action enumeration, or Greedy response would duplicate M699 without testing delayed resolution.

The EX-241 MCCFR and EX-242 ISMCTS results rule out treating generic regret matching or shared UCB visit pooling as sufficient evidence. EX-242's treatment screen crossed its registered crushed boundary. M742 must explicitly materialize sampled histories, share nodes by the acting player's complete information state, preserve world-specific legal-action availability, defer the leaf evaluator until the registered depth, then solve the resulting small subgame. It must not tune UCB/MCCFR parameters or reuse either implementation's root statistics.

## Concrete structural delta proposed for preregistration

1. Replace M718's one-shot matrix input with a scenario-trie builder. Each sampled history advances one legal action at a time; node identity is `(player, public history, that player's private rack/observation)`, while hidden opponent racks and ordered bag are excluded. Each edge records exactly which sampled worlds support it.
2. At the frozen horizon, evaluate leaves only after grouping by information state. Solve the bounded two-player zero-sum subgame using an independently checked sequence-form or exhaustive pure-policy oracle on tiny fixtures; do not use UCB statistics. If the registered action support is too large for the exact solver, fail the feasibility gate rather than silently fall back to a different solver.
3. Split deterministic fixture preparation from the timed search worker. Use a checked-in, public-state-only legal Scrabble fixture or a deterministic builder whose preparation occurs before the measured worker. Freeze its hash before running the solver. This diagnoses search cost instead of repeating M718's conflated cold-start budget. Keep an outer parent wall/RSS cap for the measured algorithm.
4. Tier 1 must include hidden-world equivalence, private-observation separation, world-dependent action availability, exact payoff parity against an independently enumerated game tree, and a deliberate strategy-fusion counterexample. Tier 2 may persist only structural counts and runtime on the frozen legal Scrabble fixture; no selected actions, regret, or competitive values.

This is an implementation-level realization of delayed-resolution subgame construction, not a claim that M718's mechanism has transferred to Scrabble. It remains high-risk: Scrabble's opponent often observes its rack, splitting hidden worlds into separate information sets, and one sampled response layer may provide little strategic value. These are empirical constraints for the fixture and subsequent fresh competitive test.

## Source transfer

Arjonilla, Saffidine & Cazenave, *Perfect Information Monte Carlo with Postponing Reasoning*, 2024, [arXiv:2408.02380](https://arxiv.org/abs/2408.02380). The transferable mechanism is to sample histories, advance one action per iteration while explicitly growing a shared subgame, postpone perfect-information leaf evaluation to a chosen depth, and solve that subgame using an imperfect-information method. Their paper evaluates five OpenSpiel games; it does not establish Scrabble benefit or feasibility. The experiment uses no source code from the paper. OpenSpiel's API documentation separately emphasizes that information states should have perfect recall and differ from ordinary observations; this supports retaining public action/history and private rack in the key, not copying an implementation: [OpenSpiel core API](https://openspiel.readthedocs.io/en/stable/api_reference.html).

## Decision

Retain M742 as the selected Search-structure hypothesis, but do not preregister or implement until the proposed fixture and bounded solver are specified precisely enough to test this structural delta. No competitive seed frame has been touched; next fresh Macondo seed remains 20297080. The active task is to turn this delta into immutable exact gates, identify an existing legal fixture without using held-out values, then preregister before code.
