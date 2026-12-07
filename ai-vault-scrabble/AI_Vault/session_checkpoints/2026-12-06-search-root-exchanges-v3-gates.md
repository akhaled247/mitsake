---
title: Search-root-exchanges exact v3 bundle gates (pre-measurement)
audience: agent
agent_load: default
date: 2026-12-06
prior_checkpoint: session_checkpoints/2026-12-06-search-root-exchanges-matched-v3-bundles.md
---

# Search-root-exchanges v3 gates passed (no invocation)

Docs-only amendment. No official seed, match, benchmark arm, commit, reset, or engine source edit. Seeds **20298895–20298934** and **20298935–20298974** remain **RESERVED_NOT_INVOKED**. Next unused **20298975**. Decision thresholds unchanged.

## Exact artifacts (on-disk SHA-256)

| Bundle | Zip SHA-256 | native `.pyd` SHA-256 |
| --- | --- | --- |
| `BENCH-search-root-exchanges-matched-v3-candidate.zip` | `c21443e6072ef73e046f7c809acec027515c5beb8216f784b11af5786af2503e` | `d9a0bc4b97eb94f3b549e97157eaef72839033c6da79ae1fce41272850d82046` |
| `BENCH-search-root-exchanges-matched-v3-baseline.zip` | `0e20efca8f5a807df95118fb92ef94c7632f589a9006b5aed6ec34eb34688871` | `76b1b37306858b43129bdb8cb36edddee7e976937c56ce6030bed332636779b8` |

Extracts at `%TEMP%\scrabble-search-root-exchanges-matched-v3-candidate-python` and `…-v3-baseline-python` match those `.pyd` hashes. v1/v2 zips unchanged and still invalid for keep/revert.

## Gates recorded

| Gate | Result |
| --- | --- |
| Full cargo (candidate native source) | **143 passed, 4 ignored** |
| Full pytest vs exact v3 candidate `.pyd` `d9a0bc4b…` | **1634 passed, 1 skipped** |
| Focused (unchanged) | baseline 18 M795 + 5 parity/telemetry; candidate those + 8 exchange |

This pytest count is the dirty-main 1634/1-skip family, **not** v1 **1630/4 fail** or v2 **1616/18 fail**. Tests gate for official measurement is **satisfied**. No score_rate, wall, or Moves/Sec from this session.

Temp candidate later produced a **non-bundle** split `.pyd` `4d89a1af…`. **Do not** pack or measure that file. Keep/revert remains the **v3** zip pair above.

## Next

`python3 benchmarks/paired_engine_benchmark.py --baseline-bundle ai-vault-scrabble/AI_Vault/experiments/BENCH-search-root-exchanges-matched-v3-baseline.zip --candidate-bundle ai-vault-scrabble/AI_Vault/experiments/BENCH-search-root-exchanges-matched-v3-candidate.zip --base-seed 20298895 --games 40 --candidate-search-root-exchanges`

Not this session. Do not use v1/v2. No strength claims.
