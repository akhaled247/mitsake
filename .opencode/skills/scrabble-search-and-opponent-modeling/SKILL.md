---
name: scrabble-search-and-opponent-modeling
description: >-
  Project-specific Scrabble search and imperfect-information methods reference
  for Mitsake: determinized/IS-MCTS, expectimax and alpha-beta, proof-number and
  endgame solving, transposition tables, move ordering, opponent rack/choice
  inference, variance reduction, adaptive simulation allocation, risk-sensitive
  and learned evaluation. Use when designing or reviewing a search, inference,
  or self-play mechanism. Route gates remain in TASK.md/CONSTRAINTS.md.
license: MIT
metadata:
  version: "1.0"
  installed: "2026-12-25"
---

# Scrabble search and opponent modeling (project-specific reference)

Candidate mechanisms, not assumptions about current Mitsake defects. Check
`RESEARCH_LOG.md` and `HYPOTHESIS_BACKLOG.md` for closed/rejected variants before
proposing; pair every mechanism with a falsifiable measurement.

## Core distinctions

- **Perfect-information subproblems** (bag empty, full rack knowledge): exact
  endgame/alpha-beta/expectimax with transposition tables, move ordering,
  admissible score bounds, and proof-number variants.
- **Imperfect-information play** (opponent rack and unseen tiles unknown):
  determinized search / IS-MCTS (information-set MCTS), belief-conditioned
  expectimax, opponent policy modeling, and public-consistent world sampling.
  Condition determinizations only on the acting player's legitimate information;
  never leak hidden tiles into inference features or selection.
- **Multi-objective play:** expected score, win probability, spread risk, and
  match-point utility differ. Specify the objective and calibration before
  comparing policies; spread is supporting evidence unless it is the registered
  primary outcome.

## Established method families

- **Determinized Monte Carlo / IS-MCTS:** sample worlds consistent with the
  public history, run search per world, aggregate action values (e.g., UCB/UCT
  with information-set or determinized-tree caveats). Watch strategy fusion and
  non-locality; compare against a strong fixed policy under matched budgets.
- **Expectimax / alpha-beta / proof-number search:** exact or bounded search in
  small/endgame states; proof-number search (Allis 1994) and its variants for
  win/loss proofs; transposition tables plus sound move ordering and dominance
  pruning. Verify any pruning bound and score accounting with differential tests.
- **Endgame solving and pre-endgame:** exact bag-empty solving, rough/sufficient
  bounds, share work across chance outcomes, and pre-endgame leave/turn strategy.
  Prioritize errors that flip a likely win to a loss.
- **Opponent rack inference:** Bayesian/conditional update over physical tile
  counts using observed plays, exchanges, passes, and public constraints; test
  calibration (Brier/log score) separately from decision value. Do not assume
  better predictive calibration automatically improves action choice.
- **Opponent move modeling:** behavior policies / likelihoods over legal plays
  conditioned on public state; distinguish fitted likelihood from a rollout
  policy. Evaluate transfer on independent opponents and fresh games.
- **Variance reduction and adaptive allocation:** paired worlds/common random
  numbers, antithetic/cluster pairing, sequential allocation of simulations to
  consequential decisions, best-arm identification; freeze stopping rules.
- **Risk-sensitive decisions and calibration:** score/return distributions,
  win-probability calibration, CVaR/utility; compare expected value vs
  risk-sensitive choice under matched compute.
- **Learned evaluators and self-play:** reuse frozen representations where
  useful; train on legitimate information; evaluate decision-level impact (not
  just loss) on fresh clusters; beware correlated states, label noise, and
  distribution shift. Prefer targeted data/hard-example acquisition when it
  changes decisions.
- **Systems efficiency:** native batched search, cache-aware board/move
  generation, allocation reduction, reproducible parallel scheduling, and
  deadline-aware time management. Faster search only matters if it converts to
  stronger decisions under the clock.

## Verification invariants

- Legal move generation, word validation, tile accounting, blanks, scoring,
  exchanges/passes, game termination, endgame scoring, and state transitions.
- Determinism/reproducibility from recorded seeds and configs; common random
  numbers across arms; no hidden-information leakage.
- Benchmark parity: same lexicon/rules/opponent versions, recorded per-move and
  game-total timing, fresh seed lifecycle, paired uncertainty, and independent
  confirmation. Use `match-experiment`, `engine-strength`, `search-diagnostics`,
  `opponent-analysis`, and `champion-promotion` for route-specific gates.

## Primary references to verify before reuse

- *Maven: World-championship-caliber Scrabble* (Artificial Intelligence,
  ScienceDirect S0004370201001667); *Scrabble endgame search*
  (DOI 10.3233/ICG-2003-26302).
- Cowling, Powley, Whitehouse, *Information Set Monte Carlo Tree Search* (IEEE
  TCIAIG, DOI 10.1109/TCIAIG.2012.2200894).
- Allis, van der Meulen, van den Herik, *Proof-number search* (Artificial
  Intelligence 1994, DOI 10.1016/0004-3702(94)90004-3).
- Bayesian rack inference and transformer evaluator notes from Cesar de Solar
  (`https://cesardelsolar.com/posts/2026-04-26-bayesian-inference-scrabble/`);
  verify version and provenance.
- Opponent modeling in Scrabble (IJCAI 2007 proceedings 239).
- Bellemare et al., *A Distributional Perspective on Reinforcement Learning*
  (PMLR v70, `https://proceedings.mlr.press/v70/bellemare17a.html`); KataGo
  self-play/data-efficiency methods (`https://arxiv.org/abs/1902.10565`).

Record source identity, revision/DOI, what is verified vs source-reported, the
cheapest decisive implementation test, and disposition in `LITERATURE.md`.
