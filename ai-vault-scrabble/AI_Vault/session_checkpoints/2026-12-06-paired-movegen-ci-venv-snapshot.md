---
title: Paired pre-screen venv snapshot + batched movegen CI
audience: agent
agent_load: default
---

# 2026-12-06 paired harness reliability (no matches)

## Route

- LOOP `NWL23-MACONDO-ELITE` / `PAIRED_ENGINE_PRESCREEN` / `DONE`
- next `PERFORMANCE_CYCLES_PAIRED_PRESCREEN_NO_PROMOTION`
- Engine cwd `mitsake/`. No champion/default change. No NASPA. No NWL23 cloud. No matches. No seed reservation. No commit.

## Delivered

1. `--snapshot-candidate` no longer runs before Mitsake venv re-invocation. Non-`--validate-only` paths re-invoke first and forward original CLI args, so `python3 benchmarks/paired_engine_benchmark.py --snapshot-candidate <path>` works from repo root without system `scrabble_native`.
2. Movegen comparison is 20 independent timed batches (20 generations after warmup each). Measurement order alternates baseline/candidate by batch. Summary records batch count, per-batch rates, paired log-ratio geometric mean with 95% Student-t CI, arithmetic delta CI, and methods. Missing/invalid rates fail closed. Batch timing still excludes startup/warmup.

Native-only zip equality and seed lifecycle (INVOKED_RETIRED then CONSUMED; failures stay INVOKED_RETIRED) are unchanged. Engine tree not edited.

## Tests

`mitsake/.venv/Scripts/python.exe -m pytest tests/test_paired_engine_benchmark.py --tb=line --override-ini addopts= -q` → **30 passed** in 1.59s.

## Next official seed

Do not invoke. Register **20298315** as `RESERVED_NOT_INVOKED` with **games >= 40** before any later paired run.

Dirty tree left in place.
