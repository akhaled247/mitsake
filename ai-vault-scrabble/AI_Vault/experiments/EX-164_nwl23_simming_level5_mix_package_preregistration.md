# EX-164 — rung 13 **court package:** depth-1 + `level5_mix` vs `macondo-simming`

**Preregistered:** 2026-10-19 (session 74, long-8h V2)

## Rationale

EX-161 halted: `level5_mix` requires `rollout_depth=1`. Package test whether richer reply model beats nested MC without depth-2 (game-theoretic reply layer vs opponent MC).

## Court package (documented multi-knob)

| Parameter | Value |
| --- | --- |
| `search_rollout_depth` | **1** |
| `search_candidates` | 8 |
| `search_trials` | 4 |
| `search_reply_eval` | **`level5_mix`** |
| `search_rollout_utility` | `legacy` |
| `search_equity_lead_floor` | omitted |
| Backend | `SCRABBLE_ENGINE=rust` |
| Opponent | `macondo-simming` |

(No depth-2 ms cap; no union pool in this package.)

## Seeds

SC-RUN: `20263221` … `20263224`; prefix: `20263221` … `20263230`.

## STOP

SC-RUN mean ≤ **−40** → no prefix.

## Commands

```text
cd ai-vault-scrabble
$env:SCRABBLE_ENGINE='rust'
python scripts/ex043_macondo_panel.py --experiment-id EX-164-SCRUN --base-seed 20263221 --games 4 --macondo-opponent macondo-simming --search-rollout-depth 1 --search-candidates 8 --search-reply-eval level5_mix --json-out AI_Vault/experiments/bench-external/EX-164_scrun_20263221_4games.json --overwrite

python scripts/ex043_macondo_panel.py --experiment-id EX-164 --base-seed 20263221 --games 10 --macondo-opponent macondo-simming --search-rollout-depth 1 --search-candidates 8 --search-reply-eval level5_mix --json-out AI_Vault/experiments/bench-external/EX-164_nwl23_simming_level5_mix_20263221_10games.json --overwrite
```
