# R1-14 — PERF-0 hot-path attribution (champion kwargs)

**Date:** 2026-10-17  
**git_revision:** `7089ceb20a3f41cd8a4dd1412968e12b175d85f7`

## Commands (verbatim)

From `ai-vault-scrabble/`:

```text
.venv\Scripts\python.exe scripts\r1_14_perf0_attribution.py --json-out AI_Vault/experiments/R1-14_perf0_attribution_python.json --overwrite
```

## Artifact

- `R1-14_perf0_attribution_python.json`

## Three-position fixtures (`search_backend=python`)

| Fixture | `wall_seconds` | `reply_fraction` | `root_fraction` | `exact_seconds` | `opponent_reply_max_score_calls` |
| --- | --- | --- | --- | --- | --- |
| opening_seed7 | 2.476 | **0.977** | 0.016 | 0 | 24 |
| after_one_greedy_opening (crowded) | 5.981 | **0.992** | 0.007 | 0 | 24 |
| empty_bag_8_rack_tiles | 0.027 | **0.890** | 0.070 | 0 | 24 |

Reply generation dominates champion `choose` on all three fixtures (>70% on crowded — **99.2%**).

## 2-game panel row

| Field | Value |
| --- | --- |
| `base_seed` | 20261601 |
| `games` | 2 |
| `total_wall_seconds` (script) | 40.568 |
| `match_eval_total_wall_seconds` | 40.427 |
| `search_backend` | python |

## Interpretation (not a strength claim)

Production rust path (R1-12) still ran Python reply max-score per trial; this baseline quantifies where wall time goes before R1-15 wires `scrabble_native.search_choose`.
