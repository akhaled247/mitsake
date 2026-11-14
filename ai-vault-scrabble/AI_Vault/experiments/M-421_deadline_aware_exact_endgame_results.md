# M-421 results: deadline-aware exact endgame

## Disposition

**Gate failed.** The first registered training state (seed 20267171, turn 10) took 6,569.5 ms end to end, exceeding the 6,250 ms ceiling. The frozen runner stopped immediately; later states/repeats were not run. M417 test remained closed.

## Diagnosis

The Rust recursion checks its deadline at node and action boundaries, and incomplete values are not memoized. However, `legal_actions` calls `pack_cross_masks` and `generate_plays_all` synchronously. Deadline checks surround recursive calls, not this move-generation work. A costly legal-action generation can therefore exceed the remaining budget before control returns to a check. The observed overrun falsifies M-421's containment prediction; the code path makes move generation the leading mechanism, but the failed run did not capture a phase timer, so that attribution remains to be measured.

## What this establishes

The bounded API's focused Rust/Python correctness tests passed before replay, but its registered real-position wall-time gate failed. No completed replay parity or fallback-regret conclusion is available. This is not a strength result and does not qualify for production use.

## Follow-up

M-422 should instrument root and recursive move-generation duration, then test cooperative cancellation inside GADDAG traversal with a deterministic legal fallback path. Preserve completed exact results and never memoize interrupted nodes. Keep the same three train/validation diagnostics for mechanism work only; no test data or champion changes.
