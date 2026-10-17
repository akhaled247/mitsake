# R1-14 — PERF-0 hot-path attribution (champion kwargs)

**Date:** 2026-10-17  
**git_revision:** `7089ceb20a3f41cd8a4dd1412968e12b175d85f7`

## Commands (verbatim)

From `ai-vault-scrabble/`:

```text
.venv\Scripts\python.exe scripts\r1_14_perf0_attribution.py --json-out AI_Vault/experiments/R1-14_perf0_attribution_python.json --overwrite
```

```text
set SCRABBLE_ENGINE=rust
.venv\Scripts\python.exe scripts\r1_14_perf0_attribution.py --json-out AI_Vault/experiments/R1-14_perf0_attribution_rust.json --overwrite
```

## Artifacts

- `R1-14_perf0_attribution_python.json`
- `R1-14_perf0_attribution_rust.json`

## Three-position fixtures (`search_backend=python`)

| Fixture | `wall_seconds` | `reply_fraction` | `root_fraction` | `exact_seconds` | `opponent_reply_max_score_calls` |
| --- | --- | --- | --- | --- | --- |
| opening_seed7 | 2.476 | **0.977** | 0.016 | 0 | 24 |
| after_one_greedy_opening (crowded) | 5.981 | **0.992** | 0.007 | 0 | 24 |
| empty_bag_8_rack_tiles | 0.027 | **0.890** | 0.070 | 0 | 24 |

Reply generation dominates champion `choose` on all three fixtures (>70% on crowded — **99.2%**).

## 2-game panel row

| Backend | `total_wall_seconds` | `movegen_backend` |
| --- | --- | --- |
| python | 40.568 | python |
| rust (post R1-15) | **18.387** | native |

## Post R1-15 rust fixtures (crowded `reply_fraction`)

| Fixture | `reply_fraction` (python) | `reply_fraction` (rust) | `opponent_reply_max_score_calls` (rust) |
| --- | --- | --- | --- |
| after_one_greedy_opening | 0.992 | **0.0** | **0** |

## Interpretation (not a strength claim)

Pre-R1-15 rust path spent ~97–99% of rollout wall in Python reply max-score; wired `search_choose` moves reply work into Rust (`opponent_reply_max_score_calls=0` on rust-eligible `choose`).
