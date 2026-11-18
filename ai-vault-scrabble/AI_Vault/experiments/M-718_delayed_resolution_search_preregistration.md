# M718 preregistration: delayed-resolution information-set search

**Date:** 2026-11-17. **Primary family:** Search structure and endgame solving (streak 1 after M717 Compute allocation). **Class:** algorithm-mechanism and feasibility prototype; no strength claim.

## Hypothesis

Delaying perfect-information leaf evaluation until after at least one opponent decision, then solving the sampled continuation as a shared information-set subgame, avoids the strategy-fusion error in a known finite hidden-world counterexample. A Scrabble adapter can represent the required per-player information sets and build a bounded public-observation subgame within a 6-second decision budget on one fresh seed-free broad-bag position.

The second clause is a feasibility hypothesis only. This registration does not claim general Scrabble value improvement, competitive strength, or a production-ready solver.

## External algorithm and transfer

Arjonilla, Saffidine & Cazenave, *Perfect Information Monte Carlo with Postponing Reasoning* (arXiv:2408.02380v1, 2024-08-05), [paper](https://arxiv.org/abs/2408.02380), [full text](https://arxiv.org/html/2408.02380), licensed CC BY-SA 4.0. EPIMC samples hidden histories, advances sampled histories by one action per iteration while building an explicit subgame, applies a perfect-information evaluator only at the chosen depth, then solves the subgame with an imperfect-information method. Their paper examines five OpenSpiel games and reports larger benefits where strategy fusion is more severe. Its finite-game result concerns strategy-fusion regions; it is not a runtime or strength guarantee for Scrabble. No source code is copied.

Scrabble information sets must distinguish each acting player's own rack and public history while excluding the other player's rack and ordered bag. The root's public action must be identical across determinizations; later decisions may differ when the acting player's own observed rack differs. Legal moves are identified by canonical placement identity, while availability remains world-dependent. Never merge states merely because their boards match.

## Tier 1: exact counterexample and independent oracle

Implement a tiny two-player zero-sum game with a hidden fair world `w0/w1`. At the root, player 0 chooses `SAFE` (payoff -0.6) or `PLAY`. After `PLAY`, player 1 receives the same observation in both worlds and must choose one shared action `X` or `Y`. Payoffs to player 0 are `w0: X=+1,Y=-1` and `w1: X=-1,Y=+1`. The exact information-set minimax value of `PLAY` is 0, so the correct root choice is `PLAY`. Per-world perfect-information minimax gives `PLAY=-1` and incorrectly selects `SAFE` (-0.6); this is the strategy-fusion control.

The delayed-resolution prototype must (a) preserve both worlds in the same player-1 information set, (b) defer the perfect-information evaluator through that decision, (c) solve the resulting information-set game, and (d) return `PLAY` with value 0, exactly matching an independently enumerated mixed-strategy/minimax oracle. The PIMC control must reproduce `SAFE`. Add complementary fixtures where the acting player's private observation differs, proving those nodes remain separate. Ties and action ordering are deterministic. No Scrabble values, seeds, or heldout outcomes enter Tier 1.

## Tier 2: Scrabble information-set semantics

On a new deterministic seed-free NWL23 fixture (fixture seed 7180001, outside the reserved source frame), find the first nonterminal root with turn 8-40, bag 10-60, acting rack size 7, opponent rack nonempty, and at least 64 legal actions. Produce two physically consistent determinizations with the same public history and acting player's observations but different hidden opponent rack/bag order. Assert that the root information set merges them, the opponent decision information set includes the opponent's own rack, and changing the acting player's own rack or public history separates nodes. Every action edge must be legal in the determinization that generated it; absent actions are not silently treated as available. Tile conservation and board/state immutability are hard gates.

Construct a depth-2 sampled subgame: one root move followed by one opponent decision, one sampled legal opponent action per history, then the frozen existing leaf evaluator. No competitive values or model comparisons are analyzed. Limit to 64 root candidates, at most 64 sampled histories, at most 1,024 information/action nodes, 6,000ms wall time, and 512MiB peak process memory. Enforce deadlines in the parent process; terminate workers on timeout. Persist only structural diagnostics (merge counts, node counts, exact calls, legal-action failures, runtime), not a selected move or regret statistic. A timeout or key/action inconsistency fails feasibility; do not expand the budget or alter eligibility after seeing the fixture.

## Falsification and continuation rules

- The mechanism hypothesis fails Tier 1 if delayed resolution merges worlds with different acting-player observations, if its root choice differs from the independent information-set oracle, or if the PIMC control does not exhibit the registered counterexample reversal.
- The Scrabble adapter fails feasibility if tile/action invariants fail, if it exceeds any fixed cap, if action identity/availability is inconsistent, or if it cannot construct the bounded tree within 6 seconds.
- Passing both tiers establishes only a correct bounded prototype and one-fixture feasibility. It does not establish lower regret or playing strength. Any value comparison requires a new preregistration, new roots, an independent oracle, and frozen equal-compute controls. Any competitive claim requires the EX-182 Macondo court and champion gates.
- M683/M694 cohorts, M687 exact outputs, M717/M716 roots and values, and all prior heldout labels are forbidden inputs. No seed reservation, production/default/champion change, or EX-182 promotion is authorized by this prototype registration.
