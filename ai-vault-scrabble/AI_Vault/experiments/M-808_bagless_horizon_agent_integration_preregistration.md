# M808 preregistration: opt-in SearchAgent bagless horizon dispatch

**Status:** registered before production-path implementation. **Class:** isolated integration/correctness; no strength claim. **Primary family:** search structure and endgame solving. **Secondary:** runtime instrumentation.

## Basis

M807 passed its local mechanism gate: common-depth alpha-beta with greedy terminal completion reached depth six on 8/8 fresh bag-empty positions with 7-14 total rack tiles. It disagreed with the current default on 6/8; without an independent value oracle or match results, this is not evidence that the new choices are better. Full bounded exact search in M805 completed only 1/8 under the same six-second cap.

## Hypothesis

An opt-in `SearchAgent` route for live bag-empty positions above the current six-tile exact threshold will call the tested common-horizon evaluator, return its last completed horizon choice, and include root generation/ranking in the existing full decision wall accounting. The existing exact solver retains priority for <=6 combined rack tiles. The new route is disabled by default and must not activate when the bag is nonempty or the total rack count is outside 7-14.

This integration passes only if focused fixtures show: exact-eligible states still route to the exact solver; bag-empty states 7-14 activate the new bounded evaluator; non-bagless states do not; all candidate keys and returned moves are legal; forced interruption retains only the last complete horizon or the static legal fallback; full decision timing is populated; and the fixed 6,000 ms evaluator budget remains within 7,200 ms total wall on the fixture cohort.

## Implementation contract

- Add a default-off constructor flag with a strict registered config guard (`Rust`, exact endgame enabled, six-second cap, 12-root equity-score-union support). Do not restrict compatible parallel rollout settings used by the M794 package because this branch is isolated to bag-empty positions.
- Reuse the M807 native broad-screen evaluator and its four-root deep set/six-ply maximum. Do not copy Macondo source.
- Leave current `exact_endgame_tile_threshold=6`, Macondo comparison settings, champion registry, and all defaults unchanged.
- Add `SearchStats` fields for route activation, completion depth, node work, fallback, and search elapsed time. Populate full decision wall/CPU-independent timing consistently with adjacent paths.
- Do not run competitive matches in this integration experiment. The known host power-state problem remains unresolved; a separate frozen fresh-seed competitive development screen is required after an appropriate host is available.

## Verification and stop rules

Run focused Rust same-horizon/interruption parity, focused Python config/dispatch/legality tests, Rust release build, maturin develop, and the script preflight. Create deterministic bag-empty fixtures rather than reusing M807 outcome positions. Stop on any source/API mismatch, illegal move, partial-depth return, tile-invariant failure, or time overrun. Record the tests and artifacts in the M808 disposition. No seed is reserved for competitive evaluation.

## Provenance and continuation

Macondo v0.13.9 `ai/bot/elite.go` (GPL-3.0) is the cited behavioral reference in M807. Mitsake implementation uses its own existing Rust code; no external source, constants, data, or assets are copied. If all integration gates pass, prepare a separate competitive preregistration on fresh official seeds only after execution-host reliability is established. Do not promote or change defaults.
