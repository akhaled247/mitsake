# M656 preregistration: square-token model resource feasibility

**Date:** 2026-11-15. **Type:** bounded infrastructure/feasibility pilot supporting a substantive Evaluation-family hypothesis; no Scrabble data, Macondo seeds, strength result, or model-selection inference. The corrected slate and selection are in `M-656_reselection_after_prior_artifact_audit.md`.

## Hypothesis and scope

A compact shared square-token transformer with a game-value head and four per-square auxiliary heads can be trained and evaluated within practical GPU resources for a later fresh-data experiment. This pilot tests model implementation/resource feasibility only. Synthetic inputs and labels do not test whether spatial heads learn useful Scrabble structure. Failure of the resource gates rejects this model scale for the available workbench; it does not falsify the strategic hypothesis.

## Frozen model and comparison

- Treatment: independently written PyTorch model, sequence length 254 (1 summary, 225 board squares, 27 tile-type tokens, 1 game token), token width 192, 8 Transformer encoder blocks, 6 attention heads, pre-norm GELU feed-forward layers, shared trunk, a 3-class W/D/L head and four 225-square sigmoid heads representing the spatial targets described in the source audit. Report parameter count from the implementation.
- Control: identical tokenization/trunk and W/D/L head, with spatial heads and their losses omitted.
- Inputs: deterministic synthetic float tensors shaped as 85 board-square planes plus 27 tile-type vectors and 72 scalar game features. Labels are deterministic synthetic targets generated from a fixed local seed. No external model code, weights, training data, lexicon, or game seed is used.
- Training: batch size 32, AdamW, fixed learning rate 1e-4, 100 warmup steps and 1,000 timed steps per arm; fixed loss weights: W/D/L cross entropy 1.0 and each spatial BCE 0.15. Use identical input batches in both arms. No tuning or retries.
- Inference: 100 timed forward passes per arm on a batch of 50 candidate states, after 20 warmups. Synchronize the GPU before timing. Record p50/p95 latency and peak allocated memory.
- Runtime: one requested Colab T4 session, one process, hard 900-second job timeout. Do not silently substitute another accelerator. Cleanup must be confirmed.

## Metrics and gates

Integrity requires finite losses/gradients/outputs, complete scheduled steps, matching model/input hashes, and clean session teardown. Resource feasibility passes only if the treatment has all of:

1. At least **500 training examples/second** over the timed interval (32,000 examples per 1,000 steps).
2. Treatment throughput at least **80%** of the value-only control throughput.
3. p95 inference latency at most **100 ms** for a batch of 50 candidate states.
4. Peak GPU allocation below **14 GiB**.

The throughput threshold projects six passes over one million positions to at most 3.34 hours of treatment training, before validation, data loading, and checkpointing. The 100 ms batch threshold leaves a bounded model-evaluation cost for a later equal-clock decision test; it is not a production latency claim. Synthetic loss values have no gate and must not be interpreted as predictive quality.

## Falsification, deviations, and limits

- Any model shape mismatch, nonfinite value, partial schedule, input/hash drift, timeout, or unconfirmed cleanup is an integrity/implementation failure. Preserve outputs and do not rerun in the same session.
- An integrity-valid failure of any numeric resource threshold rejects this model scale for the current pilot. A pass establishes only that the synthetic workload fits the observed T4 allocation.
- Colab allocation is variable. The prior smoke test observed one Tesla T4 and confirmed cleanup; it does not guarantee this allocation.
- No Macondo/Mitsake game state, label, outcome, or benchmark seed is touched. No strength, calibration, spatial-signal, generalization, adoption, or champion inference is permitted.
- A later model study requires a separate preregistration, fresh game-group-disjoint data, data-generation and privacy audit, training/validation/test freeze, a value-only ablation, and a held-out equal-compute playing-strength court. M417's 808 transitions and its consumed evaluation splits are ineligible as fresh evidence.

## External provenance and reproduction

The algorithmic motivation is Del Solar's author-reported 2026 transformer experiment (source and limits in `M-656_reselection_after_prior_artifact_audit.md`) and the Macondo `master` snapshot `e65e66e3103ee9a085e23b93865388b4608784d2`. Only the published mechanism is transferred; no Macondo code/model/data is copied. The local runner and exact input/output hashes will be recorded in the result artifact after the one frozen run.
