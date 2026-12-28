# Early/midgame opponent-threat candidate model: fresh local development probe

**Stage:** exploration / mechanism development. Fresh local diagnostic roots only;
no official seeds; no default change; no strength claim.

## Mechanism

A materially different action-value model from the closed rollout/response/WDL
families: at early/midgame positions (`bag 7–60`), predict the **opponent's
expected maximum-score reply** for each top-6 equity candidate from public
post-move board/action features, then rank candidates by
`our_immediate_score + KLV_leave - predicted_opponent_max_reply`. This targets
the variance of the champion's four sampled opponent replies, especially early
board openness and bingo/threat geometry.

## Training

- Source: archived M1474/M1475/M1476 public Search decisions with bag 7–60;
  deterministic sample of `420` states, top-6 equity candidates, `2,520` rows.
- Labels: mean native max-score opponent reply over `24` sampled public unseen
  opponent racks per candidate (no hidden actual racks).
- Features: `45` public state/action features including bag, margin, board
  geometry before/after (anchors, open TW/DW, occupancy, exposures), score,
  KLV leave, leave texture, unseen high-point/blank mass, and interaction terms.
- Models: linear and MLP-32 regression on temporal 5-fold deterministic split
  (`2,016` train / `504` validation rows).

Validation prediction quality was weak:
- Linear: validation RMSE `39.46` (scale-unstable), within-group pairwise
  ranking accuracy `0.495`.
- MLP-32: validation RMSE `7.73` vs constant baseline `8.19`, within-group
  pairwise ranking accuracy **`0.505`** (1,206 pairs) — essentially no
  candidate-level discrimination.

## Fresh local action probe

Candidate selection used the MLP-32 predicted reply score with and without the
champion score guard; `128` fresh midgame roots (`seed_start=955000000`, bag
15–40), four paired static-equity terminal proxy worlds per root:

| Arm | Changes / 128 | ΔMP | 95% CI | Δspread | 95% CI |
|---|---:|---:|---|---:|---|
| Guarded | 14 | -0.00391 | `[-0.02344, +0.01563]` | -1.127 | `[-3.621, +1.357]` |
| Unguarded | 50 | -0.02734 | `[-0.06055, +0.00391]` | -4.645 | `[-9.775, +0.377]` |

Selection wall mean `17.9 ms`, max `170.9 ms`; **0/128 over 2,000 ms**. A
preliminary 48-root probe had a positive guarded point estimate (`+0.0234 MP`,
CI crossing zero) but did not replicate on the fresh 128-root cohort.

## Group-centered follow-up

Retraining on group-centered labels and features (removing state-level scale
dominance) raised held-out within-group pairwise ranking accuracy to `0.597`
(linear) / `0.591` (MLP-32), versus `0.505` previously. However, a fresh
128-root action probe (`seed_start=956000000`, same midgame protocol) still
failed the paired proxy and clock gate:

| Arm | Changes / 128 | ΔMP | 95% CI | Δspread | 95% CI |
|---|---:|---:|---|---:|---|
| Guarded | 22 | -0.00781 | `[-0.02246, +0.00488]` | -1.346 | `[-4.064, +1.209]` |
| Unguarded | 37 | -0.01563 | `[-0.03906, +0.00684]` | -1.525 | `[-5.102, +2.031]` |

Selection wall mean `14.9 ms`, max `85.3 ms`; 0/128 clock overruns. Better
candidate-level label ranking still did not translate to paired proxy value.

## Spatial conv-net follow-up

A spatial 4-channel 15×15 board representation (before occupancy, after
occupancy, placed tiles, premium squares) plus the 45 group-centered scalar
features was trained on the same 2,520 labels (3,164-parameter conv net). It
reached validation centered RMSE `2.971` and candidate pairwise accuracy
`0.5995` (1,206 pairs), essentially the same as the centered scalar model.

Fresh `128`-root midgame action probe (`seed_start=957000000`, four paired proxy
worlds): guarded `26` changes, **ΔMP `+0.00488`** CI
`[-0.00684, +0.01660]`, Δspread `-0.104` CI `[-3.020, +2.848]`; unguarded `39`
changes, ΔMP `-0.00977` CI `[-0.03223, +0.01270]`, Δspread `-2.715` CI
`[-6.982, +1.225]`. Selection wall mean `17.3 ms`, max `169.7 ms`; zero
overruns. Both arms fail the paired-proxy gate.

## Disposition

The threat-regression model has no useful candidate-level validation
discrimination in the original formulation, and its centered scalar and spatial
conv-net follow-ups still fail the fresh-local paired-proxy gate (all intervals
cross zero with zero/negative point estimates). Do not run a Macondo panel;
close this model route without engine/default changes. Keep the artifacts for
reproducibility.

## Artifacts

- `THREAT_MODEL_TRAINING_2026-12-27.json`
- `THREAT_MODEL_ACTION_128_2026-12-27.json`
- `threat_model/threat_model_mlp32.pt`, `threat_model/threat_model_linear.pt`
- `docs/research/tools/threat_model_train.py`
- `docs/research/tools/threat_action_probe.py`
- `THREAT_MODEL_CENTERED_ACTION_128_2026-12-27.json`
- `threat_model/threat_model_centered_mlp32.pt`
- `docs/research/tools/threat_centered_probe.py`
- `THREAT_MODEL_SPATIAL_TRAINING_2026-12-27.json`
- `THREAT_MODEL_SPATIAL_ACTION_128_2026-12-27.json`
- `threat_model/threat_model_spatial_centered.pt`
- `docs/research/tools/threat_spatial_train.py`
- `docs/research/tools/threat_spatial_probe.py`
