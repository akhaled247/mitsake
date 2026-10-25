# M-128 — EX-182 court guardrail vs `macondo-hasty-cgp` (4g)

**Preregistered:** 2026-10-23 (phase exit guard; not a strength adoption EX)

## Purpose

Confirm rust court changes (M-120 equity-gap in rust) did **not** regress promotion-rung play vs **hasty-cgp** when running **baseline EX-182** search kwargs (no `depth2_equity_gap_max`).

## Court (frozen EX-182)

| Parameter | Value |
| --- | --- |
| Opponent | `macondo-hasty-cgp` |
| `search_rollout_depth` | 2 |
| `search_rollout_depth_ms_cap` | 1200 |
| `search_candidates` | 12 |
| `search_trials` | 8 |
| `search_candidate_pool` | `equity_score_union` |
| Engine | `SCRABBLE_ENGINE=rust` |

## Seeds

`20263541` … `20263544` (4g; held-out block after EX-191/192 registration).

## Command

```text
cd ai-vault-scrabble
$env:SCRABBLE_ENGINE='rust'
.\.venv\Scripts\python.exe scripts/ex043_macondo_panel.py ^
  --experiment-id M-128-GUARD ^
  --base-seed 20263541 ^
  --games 4 ^
  --macondo-opponent macondo-hasty-cgp ^
  --search-rollout-depth 2 ^
  --search-rollout-depth-ms-cap 1200 ^
  --search-candidates 12 ^
  --search-trials 8 ^
  --search-candidate-pool equity_score_union ^
  --json-out AI_Vault/experiments/bench-external/M-128_guardrail_hasty_cgp_20263541_4games.json ^
  --overwrite
```

## Pass criterion

Document mean spread + 95% CI only; **no** phase gate. Note if mean ≤ **−40** (crushed vs promotion opponent).
