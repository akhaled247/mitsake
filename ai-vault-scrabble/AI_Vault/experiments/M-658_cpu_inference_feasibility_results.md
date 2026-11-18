# M658 Stage 0B: single-worker CPU inference feasibility

**Date:** 2026-11-15  
**Primary family:** Runtime, correctness, and measurement infrastructure; no substantive-family streak change.  
**Status:** Registered CPU-feasibility hypothesis falsified for the tested 3.65M-parameter transformer. The 600-second batch sweep itself ended incomplete after exceeding its cap during unguarded warm-up forwards.

## Frozen procedure

The preregistration evaluated the independently authored M657 `SquareValueTransformer` with random weights and deterministic synthetic tensors only. CPU intra-op and inter-op threads were fixed at one; batch sizes were 1, 16, 32, 64, 128, and 256, with five warm-ups and 30 timed forwards per batch. No game logs, outcomes, seeds, or external model files were accessed.

## Measurements

Completed batch results:

| Candidate batch | p50 forward | p95 forward | Examples/s |
|---:|---:|---:|---:|
| 1 | 56.5 ms | 69.4 ms | 16.95 |
| 16 | 979 ms | 1,076.6 ms | 17.24 |
| 32 | 2,102 ms | 2,266.3 ms | 15.14 |
| 64 | 4,132 ms | 4,316.6 ms | 15.42 |
| 128 | 7,992 ms | 8,253.9 ms | 15.99 |
| 256 | no timed forwards | incomplete | — |

Peak RSS was 421,740,544 bytes and all completed outputs were finite. The primary batch-64 p95 gate was 200 ms; the observed p95 was 4.317 s, over 21 times that limit. The batch-256 gate was not measured.

## Protocol deviation and interpretation

The runner checked its 600-second cap before each timed forward but not during the five warm-ups. It consequently spent 616.28 seconds total, completed all 30 measurements through batch 128, then began the batch-256 warm-up and reached the cap before any timed batch-256 forward. The full sweep is therefore **INCOMPLETE**, not a protocol pass. Preserve the freeze, result JSON, and runner unchanged. No retry is needed to interpret the fully completed batch-64 gate: that preregistered primary feasibility condition failed by a wide margin, so this exact transformer/runtime configuration is unsuitable for full legal-candidate scoring under the intended one-worker CPU budget. The incomplete batch-256 result supports no claim about that size.

This rejects only the tested inference configuration, not learned value evaluation or spatial supervision generally. The current 8-layer, width-192 network processes only about 16 examples/second on this CPU; even one batch of 64 takes several seconds. A large training corpus should not be collected for this model as-is. The next step is a fresh three-family slate, then a materially different CPU-efficient evaluation mechanism with its own synthetic inference gate before any further data reservation.

## Reproduction and artifacts

Preregistration: `M-658_cpu_inference_feasibility_preregistration.md`. Freeze: `M-658_cpu_inference_freeze.json`. Raw measurements and gates: `M-658_cpu_inference_feasibility_results.json`. Runner: `mitsake/scripts/m658_cpu_inference_feasibility.py`. The Macondo source reference used only for mechanism analysis is pinned at commit `d69baf9821d3a954c6da968e5daca20d8e20f07d`; its local `LICENSE.md` is GPL-3.0. No code, weights, or game data were copied.
