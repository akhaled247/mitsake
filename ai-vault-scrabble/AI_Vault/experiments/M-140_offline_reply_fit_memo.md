# M-140 — Offline reply fit (exploratory block)

**Calibration block only:** seeds `20263421`–`20263430` (EX-184 main losses via **M-139** harvest).  
**No** validation-seed peek.

## Input

`traces/M-139-batch.jsonl` — **24** search positions, **4** loss games × **6** turns.

## Fit command

```text
cd ai-vault-scrabble
.\.venv\Scripts\python.exe scripts/m140_offline_reply_fit.py ^
  --jsonl AI_Vault/experiments/traces/M-139-batch.jsonl
```

## Exploratory statistics

| Field | Value |
| --- | ---: |
| `cap_hit_fraction` | **1.000** |
| Mean rollout ms | **8364.7** |
| Median bag | **63** |

Trace rows do not yet include per-position top-k equity gaps (M-138 v1 schema); fit uses **cap-hit burden** on simming **loss** trajectories as proxy for where depth-2 wall dominates reply/rollout error (**M-99** spec).

## Proposed single online knob (for **EX-197**)

| Knob | Value | Rationale |
| --- | --- | --- |
| **`search_depth2_equity_gap_max`** | **8.0** | **100%** cap-hit on calibration harvest vs **70%** on **EX-191** at gap **10.0** — tighten gate by **2.0** points to increase selective depth-1 fallback on loss paths while staying on **rust** court (M-120). |

**Not chosen:** `level5_mix` (EX-192 **NO-GO**, Python/rust ineligible mix); ms-cap / trials changes (forbidden on serial-B throughput track).

## Held-out validation

**EX-197** SC-RUN **5g** on `20263581`–`20263585` with frozen EX-182 + **`search_depth2_equity_gap_max=8.0`** only.
