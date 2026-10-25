# M-156 — Inflection ∩ cap-hit targeting

**Sources:** `M-146_inflection_summary.json`, `M-130_profile_union_cap_hits_ex182.json`, `M-133_profile_union_cap_hits_ex182.json`

## Trace cap-hit context (EX-182 @ 1200 ms)

| Artifact | Trace cap-hit | Self-play cap-hit |
| --- | ---: | ---: |
| M-130 (pre slice C) | **1.00** (24/24) | **0.9565** (22/23) |
| M-133 (post slice C) | **0.957** (22/23) | **0.9565** (22/23) |

Cap pressure is **binding** on replay trace and live self-play; effort levers must save ms **or** spend trials where equity races are tight.

## Seed targets (M-146 EX-196 replay seeds)

| Seed | Final spread | Max 1-turn drop | Drop ply | Effort hypothesis |
| --- | ---: | ---: | ---: | --- |
| **20263571** | +19 | 84 | 1 | Opening shock — equity-gap gate already addresses some openings; trial rebalance helps tight mid-race later |
| **20263572** | −28 (loss) | 92 | **12** | **Midgame** inflection — prioritize trials among top equity candidates when gaps small |
| **20263577** | −118 (loss) | 90 | **5** | Early deficit — match-margin bias may reduce overly pessimistic rollouts when behind |
| **20263574** | +116 | 115 | 14 | Large swing — cap-hit likely on depth-2; rebalance top-4 trials before tail candidates |

## Critical-ply criteria (for M-160)

1. **Trial rebalance trigger:** among top **`k=4`** root candidates, if `equity(#1) − equity(#4) < 25` points, allocate extra trials to candidates within **15** points of leader (clock-smart under fixed trial budget).
2. **Profile verification:** M-162 re-runs union + midgame profilers; success = cap-hit ↓ on trace **or** mean rollout ms ↓ on self-play with move parity on three fixtures.

## JSON paths

- `AI_Vault/experiments/M-146_inflection_summary.json`
- `AI_Vault/experiments/M-130_profile_union_cap_hits_ex182.json`
- `AI_Vault/experiments/M-133_profile_union_cap_hits_ex182.json`
