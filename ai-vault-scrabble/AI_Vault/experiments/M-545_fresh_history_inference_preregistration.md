# M545 preregistration: fresh-history bounded posterior diagnostic

**Date:** 2026-11-13. **Class:** fresh-cohort mechanism confirmation; no playing-strength claim.

## Hypothesis

On unseen public histories, Macondo v0.13.9's RangeFinder posterior can assign increased probability to the opponent's true leave under a decision-bound inference context, but a 3s cap may stop the nominal 10-leaf budget early. The M541 five-state opened-trace screen is discovery data only.

## State selection (frozen before generation)

Use M544 seeds 20269703-20269707, exactly one first qualifying public state per game, no replacements. Traverse chronological turn rows from the initial state and select the first current row where: at least five prior Mitsake/search-seat plays; bag has at least 25 tiles; the immediately preceding row was a Mitsake play placing 1-6 tiles; the current row is Macondo to move and is a play. Stop at first eligible event per game. Do not use game scores, move outcomes, inference output, or post-selection alternatives to choose states. Derive GCG main-word geometry from board deltas, extend through contiguous occupied cells, and encode every old square with dots. Compute the prior move's leave from the reconstructed rack.

## Frozen evaluation

Use the isolated M540 context-bound Macondo helper, NWL23, one thread, same fixed action seed, leaf budget10 and 3.0s decision context. Require exact history parity (events, side to move, bag, known rack) before each inference call. One call per selected state; 20s per call, 120s total, no retry. Record posterior completion, inference errors, mini-sim count, wall/context, posterior size, true-leave LiftBits vs uniform prior, and selected move.

## Gates and interpretation

Usable mechanism cohort requires five eligible states, exact parity and inference attempt on all five, and no process timeout. Report positive true-leave LiftBits count; >=3/5 is a directional mechanism confirmation only. Any result remains a diagnostic on five states, not move-strength or competitive confirmation. No defaults/champion/official threshold changes.
