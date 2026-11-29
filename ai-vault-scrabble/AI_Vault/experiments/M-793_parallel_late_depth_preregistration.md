# M793 preregistration: parallel late-game depth-four worker

**Status:** registered; implementation in progress; parity is unverified; no ladder seeds or strength claim authorized.

Current checkpoint: `M-793_implementation_checkpoint.md`. The existing adaptive and native parallel guards remain in place until parity and interruption tests pass.

## Motivation and hypothesis

M792 passed its serial feasibility gate on 12 real NWL23 positions: all six unseen=9-14 states completed depth four under 6 seconds, but the existing parallel worker rejects depth four and is hard-coded to two plies. The owner mission requires same-worker competitive comparisons. Reusing that worker without extending its transition logic would silently evaluate a different horizon.

**H1:** A pure-Rust parallel depth-four trial worker can reproduce the existing serial depth-four evaluator's value on the same prepared rack and draw-order worlds while retaining legal tile transitions, cap interruption semantics, and the frozen worker scheduler. A parity mismatch falsifies H1 and blocks all strength testing.

## Frozen implementation and correctness tests

- Preserve existing depth-two worker behavior exactly; add a dedicated four-ply continuation after its current opponent/our response sequence: opponent, us, opponent, us, using the same prepared residual bag/draw order and immediate max-score policy.
- For four plies, refresh cross masks after every simulated placement and refill each acting rack using the current serial transition's draw timing and bag exhaustion semantics.
- Keep incomplete worlds excluded from completed depth-four values; use the current legal depth-one fallback, preserve PRNG rollback, and retain the 6,000 ms cap.
- Permit depth four only for the adaptive late-game flag and the existing frozen parallel legacy-fixed, uniform-rack, spread-utility court. No other parallel family, allocator, root policy, objective, or production default is broadened.
- Deterministic fixtures must compare serial and parallel values on identical explicit hidden racks/draw orders across ordinary plays, passes, bag depletion, blank draws, board-mask updates, and 2-7 bag tiles. Require exact score/value parity where operations match, legal moves, and tile conservation. Force interruption at each simulated ply and verify incomplete status, fallback accounting, and RNG rollback.
- Add a seedless NWL23 paired route check proving the flag dispatches depth four only at unseen=9-14, parallel workers are actually used, and ordinary states remain depth two. Record full trials, fallbacks, cap overruns, wall and CPU. This remains feasibility evidence only.

## Stop conditions and follow-up

Any parity or tile-invariant failure stops the implementation. If the depth-four worker cannot complete at least one eligible trial while keeping at least 11/12 seedless states within 250 ms of the 6-second cap, close as infeasible; do not reserve official seeds. A pass permits a separate, fresh-seed SIMMING strength/total-thinking-time preregistration with frozen source hashes, paired seat swaps, identical hardware and worker count, held-out confirmation, and the owner mission's advancement gates. No strength comparison or production promotion is covered here.

## Source and provenance

Behavioral target is the Mitsake serial depth-four Rust transition used by M792. Macondo v0.13.9 `ai/bot/elite.go` motivated the unseen-count phase schedule; no external code is copied. See M792 preregistration, disposition, and raw pilot artifact.
