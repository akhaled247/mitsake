# M795 disposition: six-ply late-depth screen stopped on resource integrity

**Status:** no strength result; first-cluster integrity failure. No confirmation, promotion, or production-default change. The research goal is paused at the owner's request.

## Correctness and feasibility gates

The implementation passed its registered pre-screen gates. The parallel legacy worker now supports six plies, applies the final own move to its private board, and checks tile conservation after each simulated transition. Fixed-world Rust serial/parallel parity passed at depths 2, 4, and 6 for bag counts 2-7; the draw sequence includes an unseen blank first. Forced interruption after every ply returned no partial value. The serial interruption test preserved the legal fallback and RNG state; an actual zero-cap parallel call returned a legal fallback. Phase-boundary routing keeps depth 6 to unseen counts 9-14 and remains opt-in.

`cargo fmt --check`, `cargo check`, release PyO3 build, and all 110 tests in `tests/test_depth2_rollout.py` passed. The 12-position seedless pilot passed: all actions legal; all six eligible positions dispatched depth 6 and completed trials; controls stayed at depth 2; 16 workers were active; there were no cap/fallback decisions or >250 ms overruns; one of six eligible selected moves changed. This establishes implementation and dispatch feasibility only.

## Competitive screen and stop

The source/config freeze covers 29 SHA-256 inputs. The exact zero-game cluster preflight passed before reservation. Fresh seeds 20297469-20297476 were reserved. Cluster 20297469 ran control first and adaptive second. Control passed integrity. Adaptive was stopped by the registered arm watchdog before either complete panel was produced: `arm_watchdog_timeout`, `panel_nonzero_exit`, and `missing_panel`. The process trace covered all 22 observed Macondo helper calls; this does not make the incomplete arm a valid panel. The cluster failed integrity and the registered first-failure rule stopped collection.

The runner recorded 9,898 seconds for the adaptive arm and 10,121 seconds for the cluster, despite the nominal 900-second arm watchdog. This clock/resource telemetry discrepancy is unresolved. Preserve these recorded values and diagnose the watchdog timing before designing another long match run. No score, game outcome, or strength result was analyzed. Do not run the aggregate, retry seed 20297469, or use seeds 20297470-20297476. Retire the entire reserved block; the next fresh official seed is 20297477.

This is an operational feasibility failure, not a falsification of the six-ply strategic hypothesis. No candidate was selected. The M795 opt-in implementation is not the champion and remains disabled by default.

## Artifacts and continuation

- Preregistration, source freeze, reservation, seedless pilot source/result, frozen match runners, and raw first-cluster artifacts are in this directory.
- Exact implementation checks: `mitsake/tests/test_depth2_rollout.py`; native source: `mitsake/scrabble_native/src/search.rs`.
- Do not alter the frozen M795 runner or aggregate. On resume, first audit the watchdog/perf-counter and partial-panel behavior from the saved process records without reading game outcomes. Then choose whether any resource-feasible six-ply package merits a new preregistration; any competitive screen requires a new seed block, source freeze, and exact preflight.
- Champion, production defaults, and Git history are unchanged. No commit or push was made.
