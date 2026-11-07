# M-244 survey: chess transposition-table bound semantics

**Date:** 2026-10-31  
**Research ladder:** Chess  
**Target:** Mitsake's exact endgame alpha-beta search

## Finding

The exact solver in `mitsake/scrabble_native/src/endgame.rs` stores every alpha-beta return as an exact `i32` in `HashMap<StateKey, i32>`. A later visit to the same state returns that value without knowing whether the earlier search had a full window or cut off. Alpha-beta cutoffs produce bounds: a fail-low is an upper bound and a fail-high is a lower bound. Reusing a cutoff value as an exact value can therefore corrupt a later search window and the selected endgame move.

The bug is especially relevant here because `solve_exact` shares one memo across root actions, and transpositions can be reached under different alpha windows. The key contains the full position and root player, so key identity is not the concern; the missing bound kind is.

## Source and transfer

T. Anthony Marsland, [*Relative Efficiency of Alpha-Beta Implementations*](https://ijcai.org/proceedings/1983/184), IJCAI-83, pp. 763–765. Marsland's chess search comparison describes transposition-table entries as carrying the searched value together with whether it is exact or an upper/lower bound. The paper tests chess search refinements and notes that transposition tables provide more than a bare score. This experiment transfers only bound-aware cache semantics to Mitsake's already-exact Scrabble solver; it does not copy code or data.

## Mechanism decision

Implement a typed transposition entry (`Exact`, `Upper`, `Lower`) and alpha-beta-safe probe/store behavior in the existing exact endgame solver. This is one mechanism: make cached search results preserve the information alpha-beta actually proved. Do not add iterative deepening, aspiration windows, hash-move ordering, change the endgame threshold, or change the rollout evaluator in EX-235.

Before the panel, verify the new behavior against full-window minimax on small rack-empty-bag states and test that fail-low/fail-high entries only cut when their bound proves a cutoff. Keep the max-rack exact threshold at six and report exact solves/nodes/time. The outcome remains subject to the fixed rung-13 panel bar.

## License/provenance

The IJCAI paper is used as a published mechanism reference. No external implementation or source code is copied.
