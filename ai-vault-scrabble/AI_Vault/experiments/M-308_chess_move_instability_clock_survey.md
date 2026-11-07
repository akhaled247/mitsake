# M-308 — chess move-instability clock transfer

**Date:** 2026-11-06. **Rung:** 13 blocked. **Next package:** EX-277, move-stability-based rollout stopping/extension.

## Survey question

Can Mitsake spend its per-move search budget according to whether its leading Scrabble move remains stable as rollout evidence arrives, while holding the 6,000 ms exploration ceiling and measuring actual compute?

## Mechanism and transfer

Stockfish's iterative-deepening search tracks changes to the leading principal-variation move and uses that instability, along with evaluation changes, in its time-management calculation. The official implementation reduces allocated time when the best move remains stable and increases it when the search signal is unstable ([Stockfish `search.cpp`](https://github.com/official-stockfish/Stockfish/blob/master/src/search.cpp#L3096-L3128)). This is a chess-engine mechanism source; no Stockfish code will be copied.

The independent search basis is Buro's ProbCut, which uses correlation between shallow and deeper search values to spend effort on promising variations ([Buro 1995](https://doi.org/10.3233/ICG-1995-18202)). A first ProbCut port is rejected for this iteration: Mitsake's rollout chooser has no calibrated depth-to-depth error model, and pruning from a shallow proxy risks repeating equity-only candidate selection already tried in EX-207. It should be considered only after a separate held-out correlation study.

The selected adaptation measures temporal stability of the root rollout leader. After equal pilot batches across the root candidates, the engine compares the current leader with the previous batch's leader and checks whether the leading pair's confidence intervals still overlap. It ends early only after a preregistered stable-leader condition; otherwise it spends more of the fixed per-decision allowance, up to 6,000 ms. Treatment/control actual compute must be reported and must match within the preregistered tolerance before any exploration confirm. This changes when the engine stops a decision based on observed search instability; it does not alter the move-value objective, opponent model, tile sampler, or EX-182 court.

## Why this is distinct

- EX-227 allocated clock from static branch complexity before rollout; this proposal reacts to observed root-choice instability during the rollout.
- EX-267 conditioned a hard deadline on a rack-posterior update; it was crushed and overran. EX-268/269 tested cooperative interruption and a fixed reserve. This package keeps a simple hard 6,000 ms ceiling and changes only the stop/extend criterion.
- EX-273 used Top-Two Thompson sampling to allocate fixed rollout jobs among candidates. This package does not sample an allocation posterior; it watches repeated root rankings and can end the decision early when the same clear leader persists.
- EX-276's exact candidate-board bingo support was too costly (+73.90% compute mismatch). EX-277 does not generate bingo strata or tune its empirical-WDL estimator.

## Risks and gates

The main risk is that early stability is mistaken for correctness, particularly before a rare bingo reply appears. Batch-level root leader, top-two gap, overlap, completed/fallback trials, and actual elapsed time must be observable. The control is the same EX-182-like uniform-rack spread search at a 6,000 ms exploration cap. A five-game screen is discovery only. Do not run a confirm if treatment is crushed, code/correctness gates fail, the screen is incomplete, or actual search compute differs from control by more than 5%. A positive screen cannot clear the rung.

## Provenance and implementation boundary

Implement the rule independently in Mitsake's Rust rollout scheduler, with Python configuration and CLI wiring. Retain the existing move-value estimator and legal transition kernel. Add deterministic unit coverage for batch ranking, leader-change counting, confidence-overlap handling, the minimum-search condition, hard-cap termination, and zero/one-candidate fallback. Use focused affected tests, Rust/Python parity where applicable, and a release build before strength panels. The full project quality floors remain unchanged; the post-EX-239 exploration lane does not require a full pytest run for every package.

Seed registration: paired screens `20266109-20266113`; conditional paired 20-game exploration confirm `20266114-20266133`; conditional hasty guardrail `20266134-20266138`. Registered before EX-277 preregistration and implementation in `docs/plan/benchmark-seeds.md`.
