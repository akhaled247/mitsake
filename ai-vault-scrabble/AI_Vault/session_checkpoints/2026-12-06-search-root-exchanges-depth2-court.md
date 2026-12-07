---
title: Search-root-exchanges depth-2 court amendment (docs/ledger only)
audience: agent
agent_load: default
date: 2026-12-06
prior_checkpoint: session_checkpoints/2026-12-06-harness-search-rollout-depth.md
---

# Depth-2 court docs/ledger (no match)

Docs and seed ledger only. No engine/Rust, no harness code, no bundle/manifest edit, no git stage/commit/reset, no match.

## Harness failure (exact; no metrics)

`benchmarks/benchmark.py --base-seed 20298935 --games 40` with candidate PYTHONPATH and `MITSAKE_SEARCH_ROOT_EXCHANGES=1` failed immediately with `ValueError: search_root_exchanges requires rollout_depth=2`. Root row **20298935–20298974** is **INVOKED_RETIRED**. No panel or root JSON. No Moves/Sec or `score_rate`. No paired arm invoked. Paired **20298895–20298934** remains **RESERVED_NOT_INVOKED**. Never reuse `20298935`–`20298974`.

## Harness fix (prior session; not re-run here)

`--candidate-search-root-exchanges` sets both paired arms to depth 2; `MITSAKE_SEARCH_ROOT_EXCHANGES` remains candidate-only. Root `benchmark.py` and `run_strength_panel.py` accept `--search-rollout-depth` (default 1). Focused tests **109 passed**. **Full pytest still due.**

## Pre-measurement amendment

Paired court both arms: 6 candidates, 4 trials, `max_score`, `legacy`, WESPA, `uniform`, **depth 2**. Candidate opt-in env only. Scoring gates unchanged. Descriptive command: `benchmarks/benchmark.py --base-seed 20298975 --games 40 --search-rollout-depth 2` with candidate env/PYTHONPATH. Opponent is frozen heuristic, not Macondo.

## Seeds

| block | status |
| --- | --- |
| 20298895–20298934 | RESERVED_NOT_INVOKED (unchanged; no paired arm) |
| 20298935–20298974 | INVOKED_RETIRED (unchanged) |
| 20298975–20299014 | RESERVED_NOT_INVOKED (new replacement descriptive) |

Next unused official seed **20299015** (TASK; not a lifecycle-table pointer). Overlap preflight: no JSON and no ledger remainder overlap for `20298975`–`20299014`. Other lifecycle rows not edited.

v3 zip/native SHA-256 identities unchanged; prior exact v3 cargo **143/4 ignored** and pytest **1634 passed / 1 skipped** retained. No measurement outcome claimed.

## Next

Full pytest harness gate, then read-only `--validate-only` on reserved root/paired blocks, then descriptive then paired. Not this session.
