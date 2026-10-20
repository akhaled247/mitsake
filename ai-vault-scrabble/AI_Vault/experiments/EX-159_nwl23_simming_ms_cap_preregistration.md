# EX-159 — rung 13 improvement: depth-2 **ms cap 1800** vs `macondo-simming`

**Preregistered:** 2026-10-18 (session 73, post EX-153 **crushed**)

## Rationale

EX-153 prefix **−72.2** (95% CI **−123.5** to **−20.9**), gate **crushed**. SC-RUN was mildly positive (+18.3) — high variance vs nested-MC opponent. **Anytime search:** allocate more wall per root decision (bias–variance: lower bias, same trials).

## Court package (single knob vs EX-153)

| Parameter | EX-153 | EX-159 |
| --- | --- | --- |
| `search_rollout_depth_ms_cap` | 1200 | **1800** |
| All other kwargs | EX-151 court | unchanged |

## Seeds

SC-RUN: `20263171` … `20263174` (4g); prefix `20263171` … `20263180` (10g).

## Gates

Same as EX-153; STOP if SC-RUN crushed or wall &gt; 1200 s (scaled budget).

## Command

```text
cd ai-vault-scrabble
$env:SCRABBLE_ENGINE='rust'
python scripts/ex043_macondo_panel.py --experiment-id EX-159-SCRUN --base-seed 20263171 --games 4 --macondo-opponent macondo-simming --search-rollout-depth 2 --search-rollout-depth-ms-cap 1800 --search-candidates 8 --json-out AI_Vault/experiments/bench-external/EX-159_scrun_20263171_4games.json --overwrite
```
