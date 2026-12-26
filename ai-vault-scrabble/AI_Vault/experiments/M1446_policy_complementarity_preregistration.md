# M1446: policy complementarity and held-out terminal value

## Question

Several standalone changes to spatial selection, wider root support, and depth-two evaluation changed actions but failed or remained inconclusive against stronger baselines (M1417–M1418, M1382, M1424–M1426, M1443). Do the unchanged champion, static rank one, bounded depth-two, and fixed top-12 depth-one policies propose complementary actions whose discovery-selected portfolio has held-out terminal match-point value over the champion?

## Public root cohort and policy lock

- Generate 60 fresh local champion-self-play games with seeds 14460001–14460060. Read no game outcome for root selection. Assign each seed to early (bag 15–30) or middle (bag 7–14) by the low bit of `SHA256("M1446-phase|" + decimal_seed)`. Within the assigned phase select one eligible public root per game by minimum `SHA256("M1446-root|seed|turn")`; then select 12 independent game seeds per phase by minimum `SHA256("M1446-cluster|seed")`. If either phase has fewer than 12, stop without substitutes.
- On each of the 24 actor-public roots, lock four policy outputs: current depth-1, 6 candidates × 4 trials champion; native static-equity rank one; depth-2 spread, 6 × 4 with the existing 1,800 ms inner cap; and fixed top-12 depth-1, 12 × 4 (research comparator, no reactivation claim). No M1443 contrastive model or closed chooser is used.
- Every search choice must be legal and finish within 2,000 ms per call (maximum 2,050 ms, matching the existing route clock gate). Freeze the root public view and each distinct policy action before terminal evaluation. Stop before worlds if fewer than 6 roots contain any distinct nonchampion proposal.

## Discovery and holdout

For each root, draw eight physical worlds from its public unseen tile multiset, using deterministic world hashes. Every distinct locked action sees the same four discovery worlds and four separate holdout worlds. Apply the locked root action in a copy of each physical world, then continue to WESPA-double terminal settlement using deterministic public static-equity rank one. At each continuation turn the simulated actor receives only its own rack and public board. Use discovery terminal MP only to select the highest-mean portfolio action; exact ties prefer champion, then static rank one, then depth two, then top-12. Compare that single selected action with champion on the independent holdout worlds.

Primary: mean held-out candidate-minus-champion MP over 24 root-game clusters, with 20,000-draw cluster bootstrap, seed 14460123. Supporting: held-out spread, selected-policy counts, action overlap, per-policy holdout deltas, actual policy chooser time, and terminal work. Persist only aggregate world outcomes, public root/action hashes, and public policy provenance; never hidden racks, bag order, or move strings in progress records.

## Decision

Advance only if the action-support gate passes and held-out portfolio mean MP is at least +0.03 with cluster-bootstrap lower 95% bound above zero. A pass permits a separate serious-opponent comparison only; it does not establish strength or allow a default change. A failed action-support, clock, or value gate closes this exact portfolio. No fitting or threshold changes after outcomes.

## Integrity

Freeze runner, preregistration, SearchAgent and native source/build, lexicon, and root-policy configuration before smoke. Smoke seeds 14459001–14459006 are disjoint from main seeds and check both phase extraction, all four legal actions, public unseen-tile conservation, same-world pairing, and terminal replay. No official match seeds or cloud data. Main roots are selected without game outcomes. M1443 is closed and its contrastive proposal is excluded.
