# EX-148 — NWL23 rung 12 **level-5 panel court** (depth-2, no equity floor)

**Preregistered:** 2026-10-18 (session 71)

## Rationale

EX-147 **PASS** on L1 static parity. EX-069 on ENABLE cleared `macondo-level5-prob` with depth-2 @ 1200 ms **without** infinite equity floor. NWL23 rung 12 blocked under `equity_lead_floor=1e9` (static equity only).

## Court package (panel-only; not champion default)

| Parameter | Value |
| --- | --- |
| `search_rollout_depth` | **2** |
| `search_rollout_depth_ms_cap` | **1200** |
| `search_equity_lead_floor` | **omitted** |
| `search_candidates` / `search_trials` | 6 / 4 |
| `search_reply_eval` / `search_rollout_utility` | `max_score` / `legacy` |
| `search_candidate_pool` | `equity` |
| Backend | `SCRABBLE_ENGINE=rust` |
| Opponent | `macondo-level5-prob` |

## Hypothesis

Shallow 2-ply lookahead clears `significant_win` on NWL23 vs level-5 probabilistic opponent (replicate EX-069 mechanism on NWL23 lexicon).

## Seeds

- SC-RUN: `20263051` … `20263054` (4 games)
- Prefix: `20263051` … `20263060` (10 games)
- Main (if ambiguous): **EX-149** on `20263061` … `20263080` (20 games) — do not reuse prefix seeds

## Gates

- SC-RUN: conservative 40g wall ≤ 1200 s or STOP + `DECISION_LOG`
- S4 `classify_prefix_panel` on 10-game prefix
- Report **mean spread (95% CI)**

## Risks

EX-141 tail risk without floor (crushed panel) — SC-RUN first.

## Command

```text
cd ai-vault-scrabble
$env:SCRABBLE_ENGINE='rust'
python scripts/ex043_macondo_panel.py --experiment-id EX-148 --base-seed 20263051 --games 10 --macondo-opponent macondo-level5-prob --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --json-out AI_Vault/experiments/bench-external/EX-148_nwl23_level5_depth2_20263051_10games.json --overwrite
```

(Omit `--search-equity-lead-floor`.)
