# EX-191 — EX-182 rust court + `depth2_equity_gap_max=10.0` vs `macondo-simming`

**Preregistered:** 2026-10-23 (M-125; **S-RUNG13-RUST-COURT**)

## Hypothesis

Apply **M-95** selective depth-1 when top-2 equity gap **> 10.0**, but keep **rust** `search_choose_depth2` (M-120) so the panel stays on the EX-182 lead court — unlike **EX-188** (Python-only when gap was set).

## Court

Frozen **EX-182** except one knob:

| Parameter | Value |
| --- | --- |
| Opponent | `macondo-simming` |
| `search_rollout_depth` | **2** |
| `search_rollout_depth_ms_cap` | **1200** |
| `search_candidates` | **12** |
| `search_trials` | **8** |
| `search_candidate_pool` | `equity_score_union` |
| `search_reply_eval` | `max_score` (default) |
| `search_rollout_utility` | `legacy` (default) |
| **`search_depth2_equity_gap_max`** | **10.0** (single knob) |
| Engine | **`SCRABBLE_ENGINE=rust`** (required) |

## Seeds

| Phase | Seeds |
| --- | --- |
| SC-RUN 4g | `20263521` … `20263524` |
| Confirm 10g (only if SC-RUN mean **> −40**) | `20263521` … `20263530` |

Registered in `docs/plan/benchmark-seeds.md`.

## STOP rules

- SC-RUN: if mean spread ≤ **−40**, **no** 10g confirm (**M-127**).
- Do not change champion defaults or combine with `level5_mix` (EX-192 **NO-GO**).

## Environment

```text
$env:SCRABBLE_ENGINE='rust'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
```

Rebuild native extension after M-120 if needed: `maturin develop`.

## Command (SC-RUN)

```text
cd ai-vault-scrabble
$env:SCRABBLE_ENGINE='rust'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
.\.venv\Scripts\python.exe scripts/ex043_macondo_panel.py ^
  --experiment-id EX-191-SCRUN ^
  --base-seed 20263521 ^
  --games 4 ^
  --macondo-opponent macondo-simming ^
  --search-rollout-depth 2 ^
  --search-rollout-depth-ms-cap 1200 ^
  --search-candidates 12 ^
  --search-trials 8 ^
  --search-candidate-pool equity_score_union ^
  --search-depth2-equity-gap-max 10.0 ^
  --json-out AI_Vault/experiments/bench-external/EX-191_scrun_20263521_4games.json ^
  --overwrite
```

## Baselines (read-only)

| EX | Path | SC-RUN mean (95% CI) |
| --- | --- | --- |
| EX-182 | rust, no gap | **+61.3** (see EX-185 results md cite) |
| EX-188 | Python, gap 10.0 | **+84.3** (−46.5 to +215.0) — ambiguous 4g |

## Out of scope

- ms-cap widen, trials change, `level5_mix`, champion promotion without adoption bar.
