---
title: Paired engine pre-screen runner
audience: agent
agent_load: default
---

# 2026-12-06 paired baseline-vs-candidate pre-screen

## Route

- LOOP `NWL23-MACONDO-ELITE` / `PAIRED_ENGINE_PRESCREEN` / `DONE`
- next `PERFORMANCE_CYCLES_PAIRED_PRESCREEN_NO_PROMOTION`
- Engine cwd `mitsake/`. No champion/default change. No NASPA. No NWL23 cloud transfer. No commit. No panel/games this session.

## Delivered

- Runner: `benchmarks/paired_engine_benchmark.py`
- Tests: `mitsake/tests/test_paired_engine_benchmark.py` (focused **19 passed**; no full suite)
- Snapshot helper: `snapshot_current_engine_bundle` (overwrite refuse; manifest SHA256; no lexicon/venv copy)
- Keep/revert performance cycles must use this paired runner (`--games >= 40`), not the 4-game root harness alone.

## Lifecycle

Reuse `benchmarks/benchmark.py` helpers. One fresh `RESERVED_NOT_INVOKED` block is shared by both isolated arms. `INVOKED_RETIRED` before the first arm; `CONSUMED` only after both arms and the summary artifact succeed. Failures stay retired. `--overwrite` never reuses seeds. `20298311`-`20298314` remain **CONSUMED**.

## Identity limit

Baseline zip `ai-vault-scrabble/AI_Vault/experiments/BENCH-root-harness-20298311-engine-snapshot.zip` is a **current tested correctness-gate snapshot; baseline match identity unproven**. Not the exact four-game arm. The 4-game heuristic root result is **preliminary only**. Internal frozen-heuristic pre-screen; not Macondo; not promotion.

## Next official seed

Register **20298315** as `RESERVED_NOT_INVOKED` with **games >= 40** before any later paired run. Do not invoke it in this session.

Dirty tree left in place.
