# M699 preregistration: exact normalized-belief transposition reuse

**Date:** 2026-11-17. **Primary family:** Search structure and endgame solving (streak 2 after M698 Search). **Secondary:** Runtime, correctness, and measurement infrastructure. **Status:** preregistered before implementation and fresh seed use; post-M698 three-family slate selected this mechanism.

## Question and hypothesis

M698's exact information-set traversal stopped on its first complexity-ranked development root before any exact value was produced. The diagnostic stack placed work in repeated public-observation grouping. M699 tests whether memoizing exact, normalized belief states can reduce repeated solver work without changing any decision value.

**Hypothesis:** on fresh low-bag public roots, an exact information-state DAG that aggregates duplicate physical states and caches continuation values by `(remaining root decisions, public information key, normalized full-state distribution)` will return the same per-action values as the uncached M675 reference and reduce median expansions by at least 20% on heldout roots, without making more than two of eight roots exceed the 60-second wall cap.

The cache key retains board, both racks, bag multiset, scores, turn, scoreless count, terminal state, endgame mode, public history, root player, remaining decisions, and exact normalized `Fraction` probabilities. Hidden states are merged only when their full future-relevant state is identical. Values are conditional on normalized probability mass and scaled by the group's total mass. No approximate payoff similarity, lossy abstraction, strategy fusion, or pruning is allowed.

## Arms and exact reference

- **Control:** current M675 uncached observation-consistent fixed-action solver, evaluating every legal root play and pass with exact without-replacement chance, frozen GreedyAgent response, two root decisions, and final score spread.
- **Treatment:** M699 normalized-belief DAG solver with the same state transitions, observation partitions, action order, Greedy response, horizon, and utility. Only exact state aggregation and memo lookup differ.
- Both arms run on each identical public root and share the registered caps of 250,000 expansions, 60 seconds, and 2 GiB RSS per root/arm. A timeout, cap, parity mismatch, or incomplete legal action support fails that root; partial values are never reported as exact.
- Primary mechanism metric: paired expansion-count reduction, `(control - treatment) / max(1, control)`. Also report wall time, peak RSS, memo hits/misses, unique information states, exact per-action values, and root-by-root value deltas.
- Independently cross-check the best root action and one deterministic non-best action per root with the physical-index M681 oracle. Require exact `Fraction` equality.

## Fresh public cohort

Generate new NWL23 RandomAgent source games using disjoint local frames **6990201-6990500** (development) and **6991001-6991300** (heldout). Attempt each seed at most once; stop only after at least six development or eight heldout distinct source games have an eligible public state, or the frame is exhausted. Select at most one root per game. Eligibility uses only public information: bag count 1-3, acting rack size 7, at least two legal plays and at least two physical hidden worlds. For each game retain its eligible state with the lowest `hidden_world_count * legal_play_count`; then select roots in ascending complexity, deterministic seed/turn tie-break. Require >=6 development and >=8 heldout completed roots from >=5 distinct source games per split. Freeze the public cohort before values.

The collector must not serialize actual opponent rack, bag order, hidden rack labels, or game outcomes. M698/M697/M675 rows and actions are prohibited. No Macondo seeds or outcomes are used. Freeze collector, both solver arms, loaded native extension, interpreter, lexicon, tests, and all source hashes before the M699 frames are invoked.

## Decision rules

- **Support the mechanism in this cohort:** exact parity and all integrity gates pass; >=6 dev and >=8 heldout roots complete; heldout median expansion reduction >=20%; and no more than two heldout treatment trees exceed the control wall time by >25%.
- **Evidence against useful compression:** exact parity passes and either heldout median expansion reduction <10% or fewer than half of completed heldout roots record at least one normalized-belief cache hit.
- **Inconclusive:** all other valid patterns, or insufficient completed roots. Correctness mismatch or an unbounded resource path is an implementation failure, not evidence that the mathematical caching hypothesis is false.
- Development can identify implementation defects only. Do not tune cache-key fields, cohort ranking, utility, caps, or gates after examining development expansion/value outcomes. Any key change requires a new preregistration and fresh source frames.

No production agent, default, champion, benchmark threshold, EX-182 result, or strength claim changes under M699. Any later integration requires separate equal-compute Macondo testing and the existing official promotion court.

## External source transfer

Ginsberg (2001), *GIB: Imperfect Information in a Computationally Challenging Game*, describes partition search that stores sets of positions with exact values in a transposition table; the paper says benefit depends on the size/reuse of these sets. M699 transfers exact set-state memoization, while preserving Scrabble's physical tile probabilities and public information partitions. Source: https://www.cs.cmu.edu/afs/cs/project/jair/pub/volume14/ginsberg01a.pdf.

Long, Sturtevant & Buro (2011), *Using Payoff-Similarity to Speed Up Search*, report search reuse in Double Dummy Bridge. M699 adopts only exact identical-state caching; its approximate neighborhood/payoff similarity mechanism is explicitly out of scope. Source: https://ijcai.org/proceedings/2011/97.
