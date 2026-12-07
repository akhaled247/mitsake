---
title: Benchmark seed INVOKED_RETIRED
audience: agent
agent_load: default
---

# 2026-12-06 benchmark seed invocation lock

## Route

- LOOP `NWL23-MACONDO-ELITE` / `BENCHMARK_SEED_LIFECYCLE` / `DONE`
- next `PERFORMANCE_CYCLES_COMPARE_TO_HARNESS_BASELINE_NO_PROMOTION`
- Engine cwd `mitsake/`. No champion/default change. No NASPA. No NWL23 cloud transfer. No commit. No panel/games this session.

## Gap closed

Match subprocess can start and fail before JSON. Harness now atomically sets the exact registry row `RESERVED_NOT_INVOKED` → `INVOKED_RETIRED` **before** `subprocess.run` in `run_matched_heuristic_panel`. Success after artifact write → `CONSUMED`. Exception or nonzero exit leaves `INVOKED_RETIRED`. Never rolls back to `RESERVED_NOT_INVOKED`. `--validate-only` does not mutate the table.

`INVOKED_RETIRED` is in `BLOCKED_STATUSES` with `CONSUMED` and `RETIRED`. Missing lifecycle marker or empty/malformed table rejects execution (not treated as a mere unregistered seed). Registry reads are strict UTF-8.

## UTF-8

`docs/plan/benchmark-seeds.md` byte `0xd7` at offset 314753 replaced with UTF-8 `×` (U+00D7). Strict decode passes; no `0xd7` remains.

## Tests (focused only)

`mitsake/.venv` `python -m pytest tests/test_root_benchmark_harness.py -q` → **21 passed** (exit 0). Subprocess mocked; no real games/panels. Full suite and live benchmark **not** run.

Dirty tree left in place. No commit/reset. No champion/default change.
