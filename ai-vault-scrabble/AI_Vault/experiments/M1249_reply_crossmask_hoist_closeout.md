# M1249 reply cross-mask hoist micro-screen

**Disposition:** optimization reverted after the route-required full-suite comparison; no strength claim or champion/default change.

`pack_cross_masks(board_after, trie)` is invariant across opponent-rack trials for one candidate move. The native depth-one reply loop now computes it lazily on the first completed trial and reuses it for the rest. On the registered deterministic M1241 smoke position, 12 baseline runs had median search wall 115.502 ms (range 110.335–140.074 ms); 12 treatment runs had median 113.170 ms (range 111.142–119.263 ms), a 2.02% median reduction. All 12 runs per arm completed 40 full trials and returned legal moves. Mask builds fell from 40 to 10 per 10-root decision.

The one-position timing result is favorable but insufficient for retention. The candidate full suite reported 2,021 passed, 11 skipped, and 7 failed; the no-hoist baseline reported 2,022 passed, 11 skipped, and 6 failed. Six failures matched. The extra candidate failure was the M1026 capped-work smoke test. That test passed in isolated baseline and candidate reruns, indicating timing sensitivity, but the full-suite delta remains unresolved under the retention gate. The cross-mask source hunk has therefore been reverted. The M1241 test's stale exact-eight-root assertion was updated to check the actual invariant: at least eight unique roots, four visits each, and complete trial accounting.

Full raw timing data, suite summaries, and source hashes are in `M1249_reply_crossmask_hoist_microscreen.json` and the referenced stdout/exit artifacts. The preregistration is `M1249_reply_crossmask_hoist_preregistration.md`. Focused native/common-world checks passed 5 tests; the full candidate gate did not clear, so no source optimization is retained.
