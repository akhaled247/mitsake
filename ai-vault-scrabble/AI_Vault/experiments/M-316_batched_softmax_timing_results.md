---
title: M-316 batched normalized rack-likelihood timing results
agent_load: optional
---

# M-316: batch normalized likelihood evaluation

**Disposition:** The preregistered timing and exact-output gates passed. This is a performance result, not strength evidence.

## Frozen comparison

The 20 M315-selected M314 reply states were each evaluated through the serial and batched 64-particle posterior update with the same deterministic RNG seed. Execution order alternated by position. Both paths used Rust release, all legal replies, tau 3, public-only rack proposals, and the same transition logic.

All 20 posterior outputs matched in support and status; maximum particle-weight and ESS difference was within the registered `1e-12` tolerance. There were no errors or fallbacks in the paired states.

| Metric | Serial per-rack bridge | Batched bridge |
|---|---:|---:|
| Median complete update | 941.8 ms | 188.3 ms |
| p90 complete update | 2,856.7 ms | 2,041.1 ms |
| Maximum complete update | 5,018.4 ms | 4,224.9 ms |
| Median paired speedup | — | 78.88% |

The registered 40% median-speedup gate passed. The p90/max remain state-dependent because all legal move generation and equity evaluation still scale with the rack's action set. The result supports batching the opt-in model while keeping tau, particle count, and likelihood semantics fixed.

## Artifacts and reproduction

- [Preregistration](M-316_batched_softmax_timing_preregistration.md)
- [Complete paired JSON](M-316_batched_softmax_timing_20266169.json)
- Source: `mitsake/scripts/m316_batched_softmax_timing.py`; implementation in `mitsake/scrabble_native/src/lib.rs`, `mitsake/scrabble_engine/native_bridge.py`, and `mitsake/scrabble_engine/opponent_belief.py`.
- Release build: from `mitsake/`, `$env:VIRTUAL_ENV=(Resolve-Path ..\ai-vault-scrabble\.venv).Path; ..\ai-vault-scrabble\.venv\Scripts\maturin.exe develop --release`.
- Test: from `mitsake/`, `$env:PYTHONPATH=(Resolve-Path .).Path; ..\ai-vault-scrabble\.venv\Scripts\python.exe -m pytest tests\test_ex279_softmax_posterior.py tests\test_observed_play_posterior.py -q` (13 passed).
- Timing: from `mitsake/`, set `SCRABBLE_ENGINE=rust`, then run `scripts\m316_batched_softmax_timing.py --turn-jsonl ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-310_live_collection_20266169.jsonl --output-json ..\ai-vault-scrabble\AI_Vault\experiments\M-316_batched_softmax_timing_20266169.json`.

## Consequence

Route the opt-in EX-279 model through the batched implementation; it is output-equivalent and substantially faster in the frozen-state comparison. Register a fresh paired five-game screen before consuming new seeds. Do not infer strength from M316 or reopen EX279's retired conditional blocks. Replay spread divergence remains a separate reproducibility issue: `macondo_bot_play` launches a fresh CGP helper for each opponent turn and passes no explicit opponent RNG seed, so same Mitsake game seeds do not establish identical opponent randomness across fresh reruns.
