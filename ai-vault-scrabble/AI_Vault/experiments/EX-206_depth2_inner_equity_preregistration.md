---
title: EX-206 preregistration
agent_load: optional
---

# EX-206 — depth-2 inner static-equity alignment vs `macondo-simming`

**Preregistered:** 2026-10-26 (session 110; phase S-BELIEF-SEARCH-CORE, M-219)

## Hypothesis

The EX-182 court's depth-2 rollout mis-models both inner plies: reply and counter select by **max score** and the value never charges the opponent's kept rack. Macondo's sim (and the simming opponent itself) selects inner moves by **static equity** (score + leave) and charges both leaves at the horizon. Aligning the rollout's inner model (selection by `score + klv2 leave`; terminal value adds `− klv2(opponent post-draw rack)`) converts ambiguous-positive confirms into a **significant_win**.

**Primary intervention (single named package, both components documented):**
1. `search_depth2_inner_eval=static_equity`: inner reply + counter choose by `score + klv2 leave(remaining rack)`.
2. Terminal trial value in equity mode: `play.score − reply_score + counter_score + leave2 − opp_rack_value` (opp rack after post-reply draw).

**Evidence basis:** M-218 survey (Macondo sim mechanism; MIT crate `sim.rs` parity), M-208 reply match (max_equity 4.55% vs max_score 0.0%), EX-205 ms-sweep (cap 10000 → **−35.4**: compute on the mis-specified model hurts).

## Court (EX-182 frozen kwargs + one knob)

| Parameter | Value |
| --- | --- |
| Engine | `SCRABBLE_ENGINE=rust` |
| Opponent | `macondo-simming` |
| `search_rollout_depth` | 2 |
| `search_rollout_depth_ms_cap` | 1200 |
| `search_candidates` | 12 |
| `search_trials` | 8 |
| `search_candidate_pool` | `equity_score_union` |
| `search_reply_eval` | `max_score` (root; inner eval is the new knob) |
| `search_rollout_utility` | `legacy` |
| **`search_depth2_inner_eval`** | **`static_equity`** (treatment) vs `score` (= EX-182 baseline) |
| Sim timeout | `MACONDO_CGP_BOT_TIMEOUT_SIM=1200` |

## Seeds

SC-RUN 5g: `20263711`–`20263715`. Confirm 10g (same block, prefix): `20263711`–`20263720` if SC-RUN mean **> −40**. Registered in `docs/plan/benchmark-seeds.md`.

## Predicted diagnostic movement

- `rollout_max_equity_reply_match_rate` vs actual Macondo replies ↑ (offline audit after panel).
- Late-phase (`late`) spread share of total losses ↓ in timeline inflection summary vs EX-182 baseline timeline.
- `depth2_cap_hit_fraction` may rise (equity scoring adds leave lookups); acceptable while mean spread holds.
- Win bar: confirm 10g mean ≥ **+8** AND 95% CI lower > 0.

## Gates

- **significant_win:** mean ≥ +8 AND CI lower > 0 → rung 13 clear path (registry confirm on new seeds).
- **significant_loss:** mean ≤ −8 AND CI upper < 0 → revert knob, next mechanism from M-218 list (belief sampling or sequential halving).
- **ambiguous:** do not advance; widen to 20–40g new seeds OR iterate mechanism.
- **crushed:** mean ≤ −40 or score_rate ≤ 0.15 on SC-RUN → no confirm, major hypothesis change.

## Commands

```text
cd mitsake
$env:SCRABBLE_ENGINE='rust'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
.\.venv\Scripts\python.exe scripts\ex043_macondo_panel.py --experiment-id EX-206-SCRUN --base-seed 20263711 --games 5 --macondo-opponent macondo-simming --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 12 --search-trials 8 --search-candidate-pool equity_score_union --search-depth2-inner-eval static_equity --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-206_scrun_20263711_5games.json --overwrite
```

Confirm 10g replaces `--games 10` and experiment id `EX-206`, same base seed. Timeline replay on the confirm JSON with `--timeline-id EX-206-timeline`.
