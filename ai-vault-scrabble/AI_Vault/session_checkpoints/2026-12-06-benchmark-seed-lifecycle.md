---
title: Benchmark seed lifecycle
audience: agent
agent_load: default
---

# 2026-12-06 benchmark seed lifecycle

## Route

- LOOP `NWL23-MACONDO-ELITE` / `BENCHMARK_SEED_LIFECYCLE` / `DONE`
- next `PERFORMANCE_CYCLES_COMPARE_TO_HARNESS_BASELINE_NO_PROMOTION`
- Engine cwd `mitsake/`. No champion/default change. No NASPA. No NWL23 cloud transfer. No commit. No panel/games this session.

## Seed rules

| Field | Value |
| --- | --- |
| CLI | required `--base-seed` and `--games` (no default seed) |
| Registry | exact block in `docs/plan/benchmark-seeds.md` table with `RESERVED_NOT_INVOKED` |
| Reuse | consumed/retired records and existing BENCH/panel/reservation JSON refuse the block even with `--overwrite` |
| Consumed | `20298311`-`20298314` (first baseline) |
| Forbidden unused | P0 `20261601`-`20261640`; M952 `20298111`-`20298150`; M956 `20298271`-`20298310` |
| Next fresh | `20298315` (must be registered `RESERVED_NOT_INVOKED` before any later match) |
| Artifacts | `BENCH-root-harness-<base>.json`, `BENCH-champion_vs_heuristic_<base>_<games>games.json` |

`--overwrite` only replaces JSON after a genuinely fresh reserved block passes those checks.

## Next cycle command

1. Add a `RESERVED_NOT_INVOKED` row for the exact `base_seed`/`games`.
2. `python3 benchmarks/benchmark.py --base-seed <seed> --games <n>`
3. Mark the row `CONSUMED` after the match.

Do not invoke the consumed `20298311` block. Compare later metrics to the frozen baseline; do not treat that baseline as a performance win.

## Commands (this session; no games)

- `mitsake/.venv` `python -m pytest tests/test_root_benchmark_harness.py -q` -> 13 passed
- `mitsake/.venv` `python -m pytest --tb=line --override-ini addopts= -q` -> **1527 passed, 1 skipped, 773.63s** (exit 0)
- `python benchmarks/benchmark.py --help` -> exit 0
- `python benchmarks/benchmark.py --base-seed 20298311 --games 4 --validate-only` -> exit 2 consumed (no match)
- same with `--overwrite` -> exit 2 consumed (no match)

Dirty correctness-gate tree left in place. No commit/reset. No champion/default change.
