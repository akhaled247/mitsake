---
title: Paired match-leg isolation + panel metadata gate
audience: agent
agent_load: default
---

# 2026-12-06 paired match-leg verification (no matches)

## Route

- LOOP `NWL23-MACONDO-ELITE` / `PAIRED_ENGINE_PRESCREEN` / `DONE`
- next `PERFORMANCE_CYCLES_PAIRED_PRESCREEN_NO_PROMOTION`
- Engine cwd `mitsake/`. No champion/default change. No NASPA. No NWL23 cloud. No matches. No seed reservation. No commit.

## Delivered

`run_isolated_match` no longer calls `python -m scrabble_engine.match_eval` directly. An inline worker imports `scrabble_engine` and `scrabble_native.scrabble_native`, requires both paths under the arm extract root, requires loaded native SHA256 == `bundle_info.native_sha256`, then invokes `match_eval` with the same CLI args. Isolation paths/hashes are written to a sidecar and copied onto the panel plus summary (`baseline_match_isolation` / `candidate_match_isolation`).

Before pairing, each panel must have `agent_a=search`, `agent_b=heuristic`, `games`/`scheduled_games` equal to the requested count, `truncated`/`truncated_games=0`, `search_backend=rust`, `movegen_backend=native`, `lexicon=nwl23`, candidates 6, trials 4, WESPA double, max_score/legacy/depth 1. Mismatch fails before summary write; seed row stays `INVOKED_RETIRED`.

## Tests

`mitsake/.venv/Scripts/python.exe -m pytest tests/test_paired_engine_benchmark.py --tb=short --override-ini addopts= -q` → **52 passed** in 2.07s. No live games. No seed reservation. No full suite.

## Next official seed

Do not invoke. Register **20298315** as `RESERVED_NOT_INVOKED` with **games >= 40** before any later paired run.

Dirty tree left in place.
