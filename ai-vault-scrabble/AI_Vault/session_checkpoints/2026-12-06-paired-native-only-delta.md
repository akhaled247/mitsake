---
title: Paired pre-screen native-only bundle equality
audience: agent
agent_load: default
---

# 2026-12-06 native-only paired bundle constraint

## Route

- LOOP `NWL23-MACONDO-ELITE` / `PAIRED_ENGINE_PRESCREEN` / `DONE`
- next `PERFORMANCE_CYCLES_PAIRED_PRESCREEN_NO_PROMOTION`
- Engine cwd `mitsake/`. No champion/default change. No NASPA. No NWL23 cloud. No matches. No seed reservation. No commit.

## Delivered

- After both bundle manifests validate, `require_native_only_bundle_delta` runs **before** seed lifecycle mutation.
- ZIP members and SHA256 must match except the single declared native `.pyd`/`.so`.
- Exactly one native extension per bundle. Filenames may differ only with identical ABI/platform (filename tag + overlapping manifest `abi`/`platform`/`soabi`).
- Python/engine diffs (`game.py`, `agents.py`, `match_eval.py`, `scrabble_native/__init__.py`), extra/missing files, and ABI mismatch fail with a clear error.
- Result recorded as `bundle_comparison` in `--validate-only` JSON and the paired summary artifact.
- Focused pytest: `mitsake/.venv/Scripts/python.exe -m pytest tests/test_paired_engine_benchmark.py -q --tb=short` → **25 passed**.

## Next official seed

Do not invoke. Register **20298315** as `RESERVED_NOT_INVOKED` with **games >= 40** before any later paired run.

Dirty tree left in place.
