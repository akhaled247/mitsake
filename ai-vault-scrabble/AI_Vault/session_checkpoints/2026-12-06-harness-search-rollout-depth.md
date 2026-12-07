---
title: Harness search-rollout-depth forwarding for exchange-root
audience: agent
agent_load: default
date: 2026-12-06
prior_checkpoint: session_checkpoints/2026-12-06-search-root-exchanges-v3-gates.md
---

# Harness depth mismatch fixed (no seed/match)

Harness-only. No engine/Rust, no bundle/manifest edit, no seed-ledger mutation, no benchmark/match, no git stage/commit/reset.

## Change

- `mitsake/scripts/run_strength_panel.py`: `--search-rollout-depth` (default 1) forwarded to `match_eval`.
- `benchmarks/paired_engine_benchmark.py`: default remains depth 1; `--candidate-search-root-exchanges` sets **both** arms to depth 2; `MITSAKE_SEARCH_ROOT_EXCHANGES=1` remains candidate-only. Result depth validated; recorded in config/cli/opponent label. Other protocol knobs unchanged (6×4, max_score, legacy, WESPA, matched seeds).
- `benchmarks/benchmark.py`: `--search-rollout-depth` default 1 forwarded; recorded in report/label.

## Tests

Focused (mitsake `.venv`): `tests/test_run_strength_panel.py`, `tests/test_root_benchmark_harness.py`, `tests/test_paired_engine_benchmark.py` — **109 passed**. No full suite.

## Seeds (not touched)

Paired `20298895–20298934` left as previously reserved. This session did not read or edit `docs/plan/benchmark-seeds.md`. Owner report: descriptive `20298935` already `INVOKED_RETIRED` (no reuse). Next unused official seed remains **20298975** until ledger is next inspected.
