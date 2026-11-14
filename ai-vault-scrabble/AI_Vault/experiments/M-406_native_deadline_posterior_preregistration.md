# M-406 preregistration: native deadline-aware posterior evaluation

## Motivation and hypothesis

M-404 showed one-rack Python/native batching prevents a 10s update but causes every update to fall back. M-405's four-rack batches restored complete inference on ordinary states and fallback on the hard state, but cost 175–180ms more than a single fixed-64 native call. The remaining overhead is repeated bridge/setup calls.

**H1:** one native call that evaluates the 64 proposed racks sequentially and checks elapsed time between racks will preserve ordinary-state full-64 parity and avoid repeated-call overhead, while stopping a hard state near the 500ms posterior budget. On timeout it must return an incomplete flag; Python discards all partial likelihoods and falls back to uniform.

## Frozen comparison

- **Control:** existing `observed_play_softmax_posterior`, 64-rack unbounded native call.
- **Treatment:** new opt-in `observed_play_softmax_native_budgeted_posterior`, same proposal generator, RNG, likelihood, and 64-particle ceiling; single native call with 0.500s limit checked between racks; partial result always discarded on timeout.
- Use the same five M-403 states, five interleaved pairs per state, shared derived seeds, two excluded warm-ups, search settings, and 600s whole-run cap from M-404/M-405. These remain development states only; no game seeds or independent strength evidence.

## Correctness and validity gates

Before timing, rebuild the native extension and pass focused checks:

1. With a sufficient budget, native budgeted likelihoods and the fixed-64 path produce exactly equal posterior particles, weights, ESS and success status for identical RNG.
2. A zero budget returns incomplete before evaluating racks; the engine discards any partial weights and falls back with `inference_budget_exhausted`.
3. A deadline-limited call's completed count equals the number of returned likelihoods; no unevaluated proposals are counted as processed, and no partial posterior escapes.
4. Existing unbounded model behavior and production defaults remain unchanged.

Require all five states, 25 pairs, finite timings, treatment either complete-64 or explicit budget fallback, and no privacy/public-consistency errors. Record M-405's numeric-only timing and search counters. No move identity or score output.

## Decision rules

Efficiency passes only if at least 4/5 repetitions complete 64 particles on each ordinary state 0, 1, 2 and 4, and ordinary-state median posterior time is no more than 100ms above fixed control. Containment passes only if state 3 treatment posterior time is <=1,000ms in every repetition and every incomplete update cleanly falls back. Report paired decision time and work counters by state; descriptive state bootstrap 10,000 resamples, seed `4060001`.

If both gates pass, preregister a separate fresh M-310 audited paired screen before any strength claim. If either fails, do not promote; pursue a non-enumerative likelihood or stop this posterior line. These development states cannot be confirmation data.

## Provenance

Freeze preregistration, Rust/Python changes, focused tests, built extension, lexicon, M-403 states/trace/audit, and M-405/M-404 baselines before timing. Record hashes and incremental pair outputs in the M-406 analysis manifest. Preserve all pre-existing Rust changes; do not copy Macondo code.
