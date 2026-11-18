# M659 preregistration: factorized state/action CPU feasibility

**Date:** 2026-11-15, before implementation or measurement.  
**Primary family:** Evaluation, utility, learned value or policy models. Secondary: runtime/correctness infrastructure.  
**Family streak:** Compute 2 remains last substantive; this infrastructure gate does not advance/reset it. The later trained playing mechanism would be Evaluation, streak 1.  
**No external Macondo seeds or M658 logs are used.**

## Hypothesis

A compact factorized evaluator can encode a public root position once and score every legal root move from that cached representation and a sparse action delta within a practical single-worker CPU budget. The structural treatment is a 2-layer, width-64 square-token encoder over the 254 position tokens, followed by a move head that combines the root CLS/context token, the contextualized square tokens for placements, played-tile/blank encodings, post-move rack-leave counts, and move score/geometry. Four auxiliary per-square placement heads are attached to contextual square tokens for later training; they are not used at inference. Keep total model parameters <=1.5M. This changes inference from a full 8-layer, width-192 transformer per candidate to one context encoding plus a compact candidate head.

This study tests runtime and legal-action coverage only. It uses deterministic random weights and synthetic legal positions; it cannot test whether spatial targets improve learning or strength. The M658 Stage 0B CPU result motivates the change: full per-candidate inference required 4.317s p95 for batch 64, more than 21x its registered 200ms gate.

## Independent source transfer and provenance

Del Solar's [2026 report](https://cesardelsolar.com/posts/2026-10-18-transformer-scrabble/) reports a shared board/rack/unseen representation, training-only square placement heads, and GPU batched candidate inference. Its author reports 57.17% paired win rate on the same data after adding the spatial heads and 57.13% with a fresh seed and seat reversal; those cross-engine results are not compute-matched to Mitsake. Macondo v0.13.8's local source at commit `d69baf9821d3a954c6da968e5daca20d8e20f07d` batches post-move candidate states in `game/mlhelper.go`; local `LICENSE.md` is GPL-3.0. This is design inspection only; all code in M659 must be independently authored. The factorized architecture itself is a new compute-saving hypothesis, not a port of Macondo's implementation.

## Frozen data and measurement protocol

- Generate legal positions only in memory with Mitsake's `Game` and legal move generator. Use local deterministic game seeds **65900001-65900008**, Greedy-vs-Greedy, NWL23, and sample positions at plies 0, 5, 10, 15, 20, 25, 30, and 35 where the game remains active. These are local synthetic-fixture seeds, not external benchmark seeds; no outcomes are scored or analyzed.
- Require at least **32** distinct positions across at least six generated games. For each position, enumerate the complete legal play list once and retain every move in the evaluation batch. No equity shortlist, truncation, deduplication, or candidate filtering is permitted. Record action count and phase.
- Build root tensors and per-move sparse features from the in-memory `PublicView`, legal `Move`, and post-move rack leave. Time root feature extraction, move generation, context encoding, candidate feature construction, candidate-head inference, and total decision path separately and end to end. Assert one finite scalar value per legal play and exact returned-move identity coverage.
- CPU only; one intra-op/inter-op thread; no GPU, compilation, quantization, runtime tuning, or adaptive batch-size changes. Five warm-ups; 30 measured repetitions per position. Deterministic random initialization seed **65901**. Hard process cap **1,800 seconds**, checked before every warm-up and timed call.
- Freeze implementation source and fixtures before measurement. Record hashes, Python/PyTorch/CPU environment, per-position legal-action count, every timing row, p50/p95/max, throughput, and peak RSS. Preserve all failed/incomplete attempts; no retries on the same output/freeze.

## Preregistered gates

All must pass:

1. At least 32 valid positions from six or more games, with complete legal-action support on every row.
2. Exactly one finite candidate value for every legal play and deterministic output parity across repeated forwards on the frozen inputs.
3. Total CPU wall time from public state through complete legal-action scoring has p95 <= **250 ms** and maximum <= **500 ms** across the frozen positions.
4. Peak RSS <= **1 GiB**, parameter count <= **1.5M**, and no run timeout/crash.
5. Full protocol completes inside **1,800 seconds**.

Any failed gate rejects this factorization/runtime for the proposed direct-strength path. A pass justifies a separate full-scale study preregistration; it does not authorize training, further seeds, model claims, strength panels, or promotion. Do not alter gates after measurements.

## Falsification and next action

The mechanism is computationally falsified if complete legal-action scoring exceeds the latency gate, loses or filters legal moves, produces nonfinite/nondeterministic scores, exceeds memory, or does not complete. If it passes, preregister the training cohort and group split (M658 pilot logs may be assigned only to training), a streaming/packed data pipeline, model-adequacy rules, bounded resumable GPU jobs, sealed evaluation, and an opt-in direct strength path. The strength protocol must count model work inside a frozen total-decision budget; EX-182 stays unchanged and remains the historical promotion reference. Macondo comparisons cannot be called compute-matched until its internal deadline/stop behavior is verified.
