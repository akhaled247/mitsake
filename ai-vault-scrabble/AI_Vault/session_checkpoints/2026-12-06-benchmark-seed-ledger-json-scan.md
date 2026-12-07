---
title: Benchmark seed ledger and JSON reuse scan
audience: agent
agent_load: default
---

# 2026-12-06 benchmark seed reuse scan

## Route

- LOOP `NWL23-MACONDO-ELITE` / `BENCHMARK_SEED_LIFECYCLE` / `DONE`
- next `PERFORMANCE_CYCLES_COMPARE_TO_HARNESS_BASELINE_NO_PROMOTION`
- Engine cwd `mitsake/`. No champion/default change. No NASPA. No NWL23 cloud transfer. No commit. No panel/games this session.

## Gap closed

`seed_block_error` still requires the exact lifecycle row `RESERVED_NOT_INVOKED` and still sets `INVOKED_RETIRED` before the match subprocess. Before accepting that row it now refuses overlap with seed IDs/ranges stated elsewhere in `docs/plan/benchmark-seeds.md` (the matching lifecycle row is excluded so it does not self-collide). It also recursively scans all experiment `*.json` for explicit seed fields and numeric ranges, and fails closed on malformed/unreadable JSON. Filename-pattern-only scans no longer skip records such as `interruption_closure.json`.

Removed `next fresh official seed 20298315` from the lifecycle table notes. Next fresh remains **20298315** in `TASK.md` and this checkpoint only.

## Tests (focused only)

`mitsake/.venv` `python -m pytest tests/test_root_benchmark_harness.py -q` → **26 passed** (exit 0). Subprocess mocked; no real games/panels. Full suite and live benchmark **not** run. Ledger UTF-8 strict decode passes; no `0xd7`.

Dirty tree left in place. No commit/reset. No champion/default change.
