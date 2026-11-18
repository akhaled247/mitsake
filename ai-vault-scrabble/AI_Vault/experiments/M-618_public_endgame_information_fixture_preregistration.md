# M618 preregistration: legal Scrabble hidden-information horizon audit

**Date:** 2026-11-14. **Family:** search structure / imperfect information (second consecutive experiment). **Class:** one deterministic legal self-play fixture plus source audit; no strength panel or production change.

## Question and competing hypotheses

M617 established an abstract strategy-fusion counterexample. M618 asks whether it can occur in Mitsake's current exact endgame or fixed-root depth-2 search.

- H1: an exact-search-eligible legal public view has at least two feasible opponent-rack multisets, so full-state endgame solving can choose with hidden rack information unavailable to the actor.
- H2: at empty bag, the public unseen multiset is exactly the opponent rack, making the exact endgame state fully known; and in ordinary fixed-root depth-2 rollouts, the candidate root move is chosen before a sampled rack is evaluated, with future action generation conditioned on the acting side's own rack and public board.

## Frozen fixture and procedure

Use a fixed built-in NWL23 lexicon, greedy self-play seed **61810001**, and stop at the first real reachable turn where the bag is empty and total rack tiles are at most the exact threshold (6). Capture the complete game and the acting player's public view before choosing. Reconstruct the game with `game_from_public_view`; require tile conservation, identical board/score/turn/zero-count, identical both racks, and exact eligibility. Count the number of distinct opponent rack multisets consistent with the public unseen multiset. Run the independent Python exact solver on the reconstructed state and report its move, value, nodes, and elapsed time. Wall cap: 180 seconds; no replacement seed.

Also perform a frozen source-level horizon audit of the production eligibility path and depth-2 transition loop. For each future decision, record which rack is read, what board history is public, and whether a root candidate can vary by hidden-world sample. Do not change source or invoke non-default search modes.

## Predictions and falsification

H2 predicts exactly one feasible opponent rack multiset in the captured exact endgame, and that root candidates in the standard depth-2 path are shared across rack samples. H2 is falsified if the legal exact-eligible public view admits multiple rack multisets, reconstruction disagrees with the actual game, or source inspection finds a future action selected using an unobserved rack that the acting player does not own. If the fixed seed produces no eligible state before terminal, classify fixture acquisition infeasible; do not substitute seeds without an amendment.

## Interpretation limits

A pass rules out this specific strategy-fusion mechanism in the current exact-endgame entry path and standard depth-2 root choice. It does not show that all search modes are information-set correct, validate every rollout branch, or demonstrate competitive strength. A future multi-ply full-state search while the bag is nonempty would need its own information-set analysis. M618 is the second consecutive Search-structure experiment; the next substantive experiment must use another primary family.

## Reproduction

From repository root: `mitsake/.venv/Scripts/python.exe mitsake/scripts/m618_public_endgame_information_fixture.py`.
