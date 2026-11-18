# M658 Stage 0B preregistration: CPU candidate-inference feasibility

**Date:** 2026-11-15, before implementation and measurement.  
**Primary family:** Runtime, correctness, and measurement infrastructure; no substantive-family streak change.  
**Purpose:** decide whether the selected Evaluation/value-model candidate has a viable one-worker CPU inference path on the current Mitsake host before committing to large-scale data collection.

## Hypothesis and scope

The independently authored M657 square-token transformer, with the current 254-token/192-width/eight-layer shape, can batch-score candidate states quickly enough on the current CPU to leave a useful share of Mitsake's decision budget for move generation and search. The mechanism is only inference throughput; random weights and synthetic tensors provide no learning, prediction, or strength evidence.

Macondo's pinned source describes batched candidate-state inference after applying each candidate move and restoring hidden opponent tiles to the unseen pool. This is an algorithmic reference only. No Macondo code, model weights, or data may be copied. Source note: `https://github.com/domino14/macondo/tree/d69baf9821d3a954c6da968e5daca20d8e20f07d/pytorch` (pinned local source commit `d69baf9821d3a954c6da968e5daca20d8e20f07d`; Macondo's training package is GPL-3.0, so implementation remains independent).

## Frozen procedure

- Use the locally authored `SquareValueTransformer` implementation in `mitsake/scripts/m657_train.py`, randomly initialized with seed **65801**, `eval()` mode, and `torch.inference_mode()`.
- Use deterministic synthetic float inputs with exact shapes: board `(B,225,85)`, tile counts `(B,27,2)`, scalars `(B,72)`. Do not open or parse M658 pilot logs, game records, outcomes, or external model files.
- CPU only, one PyTorch intra-op and one inter-op thread. No accelerator, compilation, quantization, parameter changes, or source tuning after measurement begins.
- Batch sizes: **1, 16, 32, 64, 128, 256**. Five warm-up forwards per size, then 30 timed forwards per size. Record every duration, p50/p95, examples/second, peak process RSS, host/Python/PyTorch versions, thread settings, source hash, and model parameter count. Hard process cap **600 seconds**.
- Primary feasibility gate: batch-64 p95 <= **200 ms** and batch-256 p95 <= **700 ms**, with finite outputs and peak RSS <= **2 GiB**. A pass supports only the practicality of a single batched CPU forward at those sizes. A failure rejects this exact architecture/runtime configuration for full candidate scoring; it does not reject learned evaluators generally.
- No threshold changes after seeing timings. Preserve all rows and report all gates. Do not use a partial run to claim a pass.

## Falsification and next decision

The CPU-feasibility hypothesis is falsified for this configuration if any primary gate fails or outputs are nonfinite. If it passes, the next preregistered mechanism study must still measure end-to-end feature construction plus complete legal-action inference on frozen positions, and must account for that wall time inside the chosen decision-compute court. If it fails, return to the recorded three-family slate before selecting a different inference representation or compute mechanism; do not begin the large corpus collection under this architecture.

This diagnostic reserves no seeds and does not authorize training or a match. It does not alter EX-182, its thresholds, the champion, or production defaults.
