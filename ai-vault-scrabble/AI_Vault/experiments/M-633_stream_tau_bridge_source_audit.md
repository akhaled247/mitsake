# M633 source audit: streamed reply temperature is misrouted

**Recorded:** 2026-11-14. **Classification:** source-level correctness defect in an opt-in depth-2 response mode; no M603 strength data existed and no playing-strength inference follows.

## Finding

`SearchAgent` permits `reply_eval="equity_softmax_stream"` and stores the requested `depth2_reply_tau`. In `scrabble_engine/native_bridge.py`, the stream branch correctly uses the `sys.maxsize` sentinel in the `reply_topk` argument, but also passes `sys.maxsize` as the separate numeric `reply_tau` argument. Native `depth2_trial_value` recognizes the stream mode from `reply_topk == usize::MAX / 2`, then forwards `reply_tau` directly to `generate_plays_softmax_sample`. That sampler interprets its argument as the actual softmax temperature.

As a result, the current integrated stream mode does not use the caller's temperature. On 64-bit Windows, the forwarded value is about 9.22e18; for finite Scrabble equities, the resulting probabilities approach uniform over legal plays. M603's standalone sampler frequency test and timing microbenchmark called the native movegen sampler directly with T=4, so those findings remain valid for that primitive. Its depth-2 integration smoke verified only that a legal root move returned; it did not verify the reply distribution through the bridge. No M603 competitive-strength panel was run.

## Source path

- `mitsake/scrabble_engine/native_bridge.py`: the mode-to-native argument mapping has two separate values: a large mode sentinel in `reply_topk`, then another large numeric sentinel in `reply_tau` for `equity_softmax_stream`.
- `mitsake/scrabble_native/src/search.rs`: `depth2_trial_value` branches on the `reply_topk` sentinel and passes `reply_tau` unchanged to the sampler.
- `mitsake/scrabble_native/src/movegen.rs`: `generate_plays_softmax_sample` normalizes weights as `exp((equity - running_max) / temperature)`.
- `mitsake/tests/test_rust_union_candidate_parity.py`: the existing stream integration test checks only native dispatch, legal root output, and completed trials, not effective temperature or selected-reply probabilities.

## Consequences and boundaries

The M603 direct movegen correctness and runtime measurements are not reinterpreted as strength results; its registered runtime gate failed. The integrated `equity_softmax_stream` reply mode is not faithful to its documented fixed-temperature model and must not be used as a calibrated opponent policy until repaired and tested end to end. This defect does not affect the M632 action-likelihood analysis, which independently reconstructs legal moves and calculates Python log-softmax from the frozen temperature map.

## Required repair checks

1. Forward `depth2_reply_tau` as the numeric temperature for fixed stream mode; preserve its separate mode sentinel.
2. Add an opt-in phase stream mode using M632's frozen T6/T4 map. In a simulated root trial, compute the opponent decision's public bag count as the pre-root bag minus the refill available for the placed root tiles; phase is `>=10` versus `<10`.
3. Verify the exact forwarded temperature and the phase bag-count arithmetic in Python/native bridge tests.
4. Compare the integrated native sampler's empirical frequencies on deterministic legal fixtures against independently enumerated full-support probabilities for fixed T4 and both phase temperatures. Require total variation <=0.02, all unique actions in support, seeded determinism, and unchanged legal transitions.
5. Run a new runtime feasibility gate before registering any strength panel. Preserve M602's small-screen harm result and M603's isolated runtime failure as competing evidence.

No source code from external projects is copied. The streaming algorithm remains the project implementation; only the bridge semantics require correction.
