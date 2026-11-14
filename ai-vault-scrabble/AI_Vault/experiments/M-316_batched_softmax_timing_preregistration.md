---
title: M-316 batched normalized rack-likelihood timing preregistration
agent_load: optional
---

# M-316: batch normalized likelihood evaluation

**Registered:** 2026-11-07, after EX-279 screen/replays and before implementation. **Type:** fixed-position performance and exact-output experiment; no strength claim, no new strength seeds, no default changes.

## Hypothesis

EX-279's normalized all-legal likelihood passed the per-update 6,000 ms feasibility gate (median 931 ms, p90 2,887 ms) but increased total mean search compute by 13.65% against control. The current implementation crosses Python/Rust and parses/repackages the same board and cross masks once per particle. A batched Rust API that processes the full 64-rack particle batch under one native call, reusing parsed board, masks, and trie access, will preserve each likelihood while reducing median complete posterior-update time by at least 40% versus the current serial native-call path.

## Frozen data and measurement

- Reuse exactly the 20 earliest eligible M314 live replies already selected and measured in M315; do not choose positions based on timing.
- For each state, reconstruct the same previous/current public views and prior move. Use M315's deterministic seed derivation, 64 particles, tau=3, current transition rules, and all public-only state.
- Run serially on the same machine/runtime with the release extension. For each position, measure both complete updates, current path then batched path, alternating order by position. Use the identical RNG seed for the paired calls.
- Compare update status, fallback reason, particle keys, weights, particle count, and ESS. Require exact discrete agreement and each normalized weight within absolute 1e-12; no timing interpretation if any parity mismatch occurs.
- Primary metric: paired median total wall-time speedup `(old-new)/old`, computed across the 20 complete updates. Secondary: p50/p90/max wall time, per-position ratios, and Rust call count. No panel or strength inference.

## Decision criteria

Support the batching mechanism only if parity passes all 20 states and paired median complete-update time improves by at least 40%. Otherwise reject or refine the batching hypothesis based on profiling evidence; do not reduce particle count or change temperature in this experiment. A speed pass authorizes design of a new matched-compute strength preregistration; it does not authorize a strength claim or production default change.

## Falsification and risks

The hypothesis is falsified for this architecture if batching preserves outputs but misses the 40% median speedup. A parity difference is an implementation failure. Remaining costs may be legal move generation and equity evaluation rather than bridge overhead; record that distinction if the measured speedup is small. The M314 data are reused only for fixed-position runtime and parity, never for a new strength estimate. Replay spread divergence observed after EX-279 remains a separate harness/opponent-variability question.

## Reproduction source

M315 selection and reconstruction: `mitsake/scripts/m315_ex279_timing_gate.py`, input `AI_Vault/experiments/traces/M-310_live_collection_20266169.jsonl`, with deterministic M314-eligible first replies per game. M315 timing artifact: `AI_Vault/experiments/M-315_EX279_timing_20266169.json`. Exact command and M316 implementation hash to be appended to the result record.
