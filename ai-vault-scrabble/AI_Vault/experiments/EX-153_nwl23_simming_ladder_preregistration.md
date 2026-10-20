# EX-153 — NWL23 rung 13 `macondo-simming` (EX-151 court)

**Preregistered:** 2026-10-18 (session 73)

## Rationale

Rung 12 cleared with depth-2 @ 1200 ms, `search_candidates=8`, no equity floor. Simming opponent runs **nested Monte Carlo** per move (Macondo `SIMMING_BOT`) while we use shallow 2-ply search — a **POMDP / nested-learning** mismatch. First formal probe reuses the only NWL23 court with `significant_win` vs static level-5 before one-knob amendments.

## Court package (panel-only)

| Parameter | Value |
| --- | --- |
| `search_rollout_depth` | 2 |
| `search_rollout_depth_ms_cap` | 1200 |
| `search_candidates` | 8 |
| `search_trials` | 4 |
| `search_equity_lead_floor` | omitted |
| `search_reply_eval` / `search_rollout_utility` | `max_score` / `legacy` |
| `search_candidate_pool` | `equity` |
| Backend | `SCRABBLE_ENGINE=rust` |
| Opponent | `macondo-simming` |

## Seeds

- SC-RUN: `20263111` … `20263114` (4 games)
- Prefix: `20263111` … `20263120` (10 games)

## Runtime STOP (SC-RUN)

- Projected from N-50: ~104 s/game Macondo wall alone; budget **≤ 900 s** total SC-RUN wall or STOP + `DECISION_LOG`
- **Crushed:** mean spread ≤ **−40** after 4 games → STOP formal prefix; disposition **BLOCKED**; next EX names one knob only (e.g. ms cap 1800, trials 8)

## Gates

- S4 `classify_prefix_panel` on 10-game prefix
- Report **mean spread (95% CI)**

## Commands

```text
cd ai-vault-scrabble
$env:SCRABBLE_ENGINE='rust'
python scripts/ex043_macondo_panel.py --experiment-id EX-153-SCRUN --base-seed 20263111 --games 4 --macondo-opponent macondo-simming --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 8 --json-out AI_Vault/experiments/bench-external/EX-153_scrun_20263111_4games.json --overwrite

python scripts/ex043_macondo_panel.py --experiment-id EX-153 --base-seed 20263111 --games 10 --macondo-opponent macondo-simming --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 8 --json-out AI_Vault/experiments/bench-external/EX-153_nwl23_simming_20263111_10games.json --overwrite
```

(Omit `--search-equity-lead-floor`.)
