# M633 preregistration: streamed reply temperature bridge repair

**Date:** 2026-11-14. **Class:** runtime/correctness implementation repair plus bounded sampler feasibility check. **No game panel, seed block, strength claim, default, or champion change.** This is the prerequisite selected by M632's post-disposition slate before any strategic transfer test.

## Source finding and objective

The current `equity_softmax_stream` bridge uses `sys.maxsize` both as a mode sentinel and as the numeric `reply_tau`. Rust recognizes the mode from `reply_topk`, then forwards `reply_tau` directly to `generate_plays_softmax_sample`. M633 will separate the mode marker from the temperature and add an opt-in phase stream using the independently confirmed M632 map: T6 when the public bag before the simulated opponent reply is at least 10, else T4.

For a root play with `k` placed tiles and public pre-root bag count `b`, the simulated public bag before the reply is `b - min(k,b)`. This models the known refill count without using hidden drawn tile identities. Root draw tile identities remain outside the opponent reply model.

## Frozen technical gates

1. Fixed stream bridge mode must forward the configured positive numeric `depth2_reply_tau` unchanged; the full-support mode marker remains in its distinct argument.
2. Phase stream must resolve temperatures exactly to T6/T4 at projected reply-bag boundary 10, including bag exhaustion and root plays that draw fewer tiles than placed.
3. A deterministic legal fixture must compare empirical streamed reply frequencies with independently enumerated categorical softmax for T4, T6, and phase-selected T6/T4. Use 100,000 seeded draws per condition; require total variation <=0.02, exact unique-action support, deterministic replay for fixed seed, and legal reply outputs.
4. Python bridge unit checks must assert the exact native argument tuple for fixed stream and phase stream modes. Rust unit checks must assert phase projection and exact temperature at both sides of the boundary.
5. Run the existing frozen M603 12-position microbenchmark unchanged, comparing the fixed T4 stream sampler with the full-support collector. Preserve M603's gate: >=25% lower median runtime overall and at least 8/12 positions faster. Do not change fixture, repetitions, statistic, or threshold. Record the phase T6/T4 sampler timings descriptively on the same positions.
6. Correctness failure rejects the integration. A runtime-gate miss rejects the performance claim but does not invalidate sampler probability correctness. No competitive panel may run under either condition.

## Scope and analysis rules

Keep `equity_softmax_stream` fixed-temperature semantics; add a separately named opt-in `equity_softmax_phase_stream`. The phase mode uses only public `bag_count` and the simulated root placement count. Preserve full legal reply support, canonical deduplication, RNG determinism, no-play behavior, and current search utility. Historical M602/M603 files remain immutable. Reusing the M603 fixtures is permitted only for this implementation correction and runtime reproduction; no M602/M603/M632 game outcomes are used for tuning or strength analysis.

Use `mitsake/.venv/Scripts/python.exe` for Python checks and the installed release extension built from the frozen source. Freeze implementation and fixture hashes before running the distribution and runtime gates. If M633 passes, M634 will independently preregister a fresh matched-compute Macondo strength screen for the frozen T6/T4 phase reply policy. M634 requires new seeds and cannot pool or tune on M602/M603/M632 outcomes.

## Reproduction

Exact commands and final source/test/fixture hashes will be recorded in `M-633_streaming_reply_bridge_correctness_results.md`. No production default or official promotion court changes are permitted.
