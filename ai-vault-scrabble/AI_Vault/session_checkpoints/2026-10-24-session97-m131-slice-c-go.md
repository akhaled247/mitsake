# Session 97 — M-131 slice C go/no-go

**Date:** 2026-10-24  
**Phase:** S-RUNG13-SERIAL-B  
**Git:** `4818b79` dirty  
**Slice:** M-131 (doc only)

## Decision

**GO** for M-132: amortize unseen→pool build for `sample_opponent` in `scrabble_native/src/search.rs` (semantics-preserving cap-path). **NO-GO** on `pair_trial_samples` court flip, equity pruning, GADDAG.

## Artifact

`experiments/M-131_throughput_slice_c_go_no_go.md`

## Next

M-132 implement + full pytest; M-133 re-profile vs M-130 JSONs.
