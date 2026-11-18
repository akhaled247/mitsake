# M628 preregistration: shared-history action value in legal Scrabble states

**Date:** 2026-11-14  
**Status:** preregistered before implementation and data collection.  
**Primary family:** Search structure and endgame solving.  
**Secondary family:** Belief state / hidden-information modeling.  
**Family routing:** M626 was Evaluation/utility (streak 1). M627 ended at protocol feasibility and did not test a playing mechanism. M628 changes the substantive family; on substantive disposition, the Search structure/endgame streak becomes 1.  
**Scope:** exact finite mechanism diagnostic only; no engine-strength or production claim.

## Hypothesis

In fresh legal NWL23 game states, there are later decision points that share the same full observation for the acting player across multiple feasible opponent-rack assignments, but those assignments produce different best future actions once the opponent's next reply is evaluated. A worldwise chooser then has a positive clairvoyance advantage over one action chosen for the shared information set.

This is a hypothesis about a possible deeper search architecture. M618's source audit remains authoritative: the current fixed-root depth-2 path was information-set consistent on its audited horizon. M628 does not claim an existing Mitsake defect and does not re-test M520-M522 fixtures.

## External mechanism transfer

Cowling, Powley, and Whitehouse's 2012 ISMCTS paper pools action statistics at information-set nodes to avoid duplicated determinization work and incompatible worldwise decisions. The paper's empirical domains were not Scrabble; transfer is unverified. OpenSpiel lists IS-MCTS as implemented but lightly tested. Sheppard's 2007 Scrabble opponent-model paper describes a rack prior combined with likelihood of the observed move; M628 deliberately does not claim to estimate that posterior. Source and limits are recorded in `M-627_post_disposition_research_slate.md`.

## Fixed data construction

- Use standard NWL23 and `Game.new` with **40 fresh seeds `20270693-20270732`**, sequentially assigned: first 20 development (`20270693-20270712`), next 20 held-out (`20270713-20270732`). These are state-discovery seeds, not a competitive panel. Do not use M627's retired seeds or any M621 held-out data.
- Generate each game with deterministic `GreedyAgent` self-play. Capture at most the first state satisfying: turn index 8-35; at least 8 board tiles; bag size at least 21; and 2-64 legal plays for the acting rack. A seed with no eligible state is retained as no-state; no replacement seeds.
- From the captured full state, create a fixed set of at most 65 worlds: the actual hidden-rack split plus 64 deterministic alternative opponent racks. Set the proposal RNG seed to `(game_seed * 1_000_003 + len(history) * 9_176 + 628) mod 2^32`. Make at most 512 proposals; each proposal chooses `k` uniformly from `{1,2,3}`, samples `k` distinct rack indices and `k` distinct indices from `range(0, bag_size - 14)`, then swaps those rack/bag-prefix tiles from the original state. Preserve the last 14 bag tiles in order. Deduplicate by opponent-rack multiset and record all proposals and retained worlds. The unseen multiset, board, acting rack, scores, turn, and bag count must remain identical; every world must pass the 100-tile/two-blank invariant. These are feasible current-state determinizations for an adversarial diagnostic; they are **not** a posterior sample and receive equal diagnostic weight.
- In every world, play the same deterministic Greedy root action. Then let the opponent choose with the same Greedy policy using that world's own rack. Preserve a world only if the game remains live and both moves are legal. Group worlds by exact complete public history and observation after those two actions: board, root rack, unseen tile multiset, scores, side to move, bag count, scoreless-turn count, and full public move/score history must all match. The common 14-tile bag suffix ensures identical refill tiles through these two moves. Require at least two distinct opponent racks in a group.
- If a seed yields multiple common-history groups with at least two worlds, select the group with the most distinct opponent racks; break ties by lexicographically smallest SHA-256 of the canonical serialized observation key. Record all group counts, but use only this selected group for that seed's primary gap.
- At that shared information set, enumerate the complete common legal root action set: every legal play, every legal exchange, and pass. Reject a group if legal action identities differ across worlds or any action fails independent `Game.apply` validation in a world.
- For each common root action and each retained world, apply the action and one deterministic Greedy opponent reply, then record root-oriented score difference relative to the common starting score margin. If the game ends during this short continuation, use the engine's actual terminal-adjusted scores. This is an exact value for the frozen deterministic two-action continuation; it is not a full-game expectation or minimax value.
- Canonical action identity is `(kind, tie_key(move))`, using the repository's `moves.tie_key`; for equal values choose the lexicographically smallest identity. For each held-out seed group, compute `shared = max_a mean_w V(a,w)` and `worldwise = mean_w max_a V(a,w)`, with equal weights over the retained diagnostic worlds. The primary mechanism statistic is `gap = worldwise - shared`; also record the number of distinct worldwise maximizing actions. The gap is a finite sampled-belief value-of-information diagnostic, not expected competitive points.

## Preregistered gates

1. **Correctness/feasibility:** all captured states and worlds pass tile and blank conservation; both common-path moves and all evaluated root actions pass legal application; all common observation keys match exactly within a group; all finite continuations terminate or reach the fixed one-reply cutoff. Stop and classify implementation/integrity failure on any mismatch. Aggregate collection and analysis cap: 1,200 seconds; per seed cap: 60 seconds.
2. **Cohort sensitivity:** held-out feasibility requires at least 10 of 20 seeds to produce one eligible common-history group with at least two distinct hidden-rack worlds. Below 10, classify as a feasibility/sensitivity failure, not evidence that the mechanism is absent generally.
3. **Mechanism signal:** among the 20 held-out seed-level gaps (zero for seeds with no eligible group), require at least 3 seeds with different worldwise maximizing actions, mean gap at least 5 points, and a 20,000-resample seed-cluster bootstrap 95% lower endpoint above zero.
4. **Mechanism falsification for this sampled distribution:** if the cohort sensitivity gate passes and either at most one held-out seed has different worldwise maximizing actions or the bootstrap 95% upper endpoint for mean gap is below 5 points, reject the registered material-divergence hypothesis for this fixture distribution. Otherwise report inconclusive. Do not tune the world mutation, policy, horizon, support, metric, or threshold after inspecting held-out results.

The development split may be used to debug the implementation and freeze the analyzer. Freeze code, constants, hashes, and development analysis before opening held-out values. Report every seed attempt, captured-state count, retained-world count, common-history group, action count, gap, runtime, and failure reason.

## Risks and limits

- The diagnostic worlds are tile-conserving feasible assignments, not samples from the true posterior conditioned on every historical opponent action. Equal world weights are an explicit controlled belief and do not estimate real-game frequencies.
- Deterministic Greedy self-play and one Greedy reply restrict the result to a small policy and horizon. A positive gap proves only that information-set action pooling can matter in these legal finite subgames; it is not evidence of general playing-strength improvement.
- The full legal root action set avoids a top-K support artifact, but the fixed one-reply continuation omits deeper search and stochastic chance after the common history.
- No production code, default, champion, official Macondo court, or promotion threshold may change from this diagnostic. Keep M621 held-out values sealed.

## Falsification and next step

If the held-out cohort is sensitive but the material-divergence gate fails, archive the result as a negative/inconclusive mechanism finding and do not implement production IS-MCTS on this evidence. If it passes, the next experiment must separately test an observation-keyed shared-history search against the current policy at equal node/time budget on new held-out states. It must not reuse the discovery cohort for strength confirmation.

## Reproduction artifacts

Before the first run, create an implementation freeze containing the runner and analyzer hashes; `game.py`, `agents.py`, `moves.py`, `rules.py`, `board.py`, and `tiles.py` hashes; NWL23 hash; seed split; world-sampling seed rule; exact action/value/tie definitions; node/work caps; and this preregistration hash. Archive development and held-out JSON separately, with held-out files unread until the freeze and development analysis are recorded.
