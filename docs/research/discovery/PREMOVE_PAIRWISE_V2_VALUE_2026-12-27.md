# Action-specific value follow-ups: post-action afterstate, pairwise v1, and paired-world pairwise v2 (negative)

Stage: exploration / mechanism development. Fresh local development probes only;
no official seeds were reserved or consumed, and no strength or promotion claim
follows.

## Post-action afterstate model (closed)

The 30-feature both-rack residual model was retrained on post-action rows from
M1373 (`188,346` rows): state/features are taken after the candidate action
(board, scores, bag, both post-action racks), with outcome label from the actor's
perspective. Internal calibration was strong:

- Validation: baseline Brier `.32085` / logloss `.49612` -> model `.28421` / `.43630`.
- Heldout: baseline Brier `.31183` / logloss `.48658` -> model `.28198` / `.43947`.

Fresh local bag 1-6 action probe (`48` roots, `16` selection worlds, `8` paired
proxy worlds, seeds `919500000*`):

- Guarded (`score >= champion score`): `13/48` changes; paired proxy MP delta
  **`-0.00521`** CI `[-0.01823, +0.00521]`; selection wall mean `264.2 ms`,
  p95 `794.6 ms`, max `1493.0 ms`.
- Unguarded: `31/48` changes; MP delta `+0.01953` CI `[-0.01042, +0.05599]`.
- No clear edge, guarded direction negative; closed without integration.

## Preliminary pairwise v1 (superseded, closed)

A small pairwise ranker trained on `159` usable states (`645` pairs) from
M1474/M1475/M1476 with independent world seeds per candidate (high label noise).
Fresh local bag 1-6 probe (`48` roots, 8 proxy worlds):

- Guarded: `12/48` changes; MP delta `+0.00260` CI `[-0.00521, +0.01302]`.
- Unguarded: `33/48` changes; MP delta `-0.01172` CI `[-0.04557, +0.01693]`.
- Model-vs-proxy Spearman `.229`, pairwise accuracy `.636`; clock max `49.9 ms`.

Superseded because the tiny training set and unpaired selection worlds left too
much label noise; v2 below fixes those issues.

## Pairwise v2 with paired worlds (negative)

### Training

- Source: `655` archived public near-endgame decision states (`bag 1-10`) from
  M1474, M1475, M1476; `6` equity-ranked candidates per state, matching the
  champion candidate pool.
- Labels: terminal continuation proxy over **paired world seeds shared across
  all candidates** (`8` worlds per train state, `12` worlds per validation
  state). States whose candidate means were all tied were uninformative for
  ranking and dropped: `305` train groups / `60` validation groups
  (`1,830` train rows / `360` validation rows), `3,086` weighted train pairs.
- Features: `83` inputs = `55` state/action features (public pre-move state +
  candidate score, leave KLV/face/blanks/S/vowels/distinct, board geometry
  changes, interactions) plus `28` candidate-set-relative features (difference
  from group max and mean for selected score/leave/equity/geometry features).
  No move outcome, owner-map, or private-state leak.
- Objective: weighted pairwise logistic rank loss, weight = paired-world mean
  value gap. Models: linear, MLP-32, MLP-64; epoch selected on held-out
  validation pairwise accuracy.

Held-out validation pairwise accuracy vs paired-world values:

| ranker | train | validation |
|---|---:|---:|
| equity order (baseline) | 0.600 | 0.559 |
| linear pairwise | 0.599 | 0.614 |
| MLP-32 pairwise | 0.790 | **0.662** |
| MLP-64 pairwise | 0.902 | 0.637 |

MLP-32 was selected on validation. Its held-out ranking edge over equity is
real, but see the fresh action transfer below.

### Fresh local action probe (bag 1-6)

- `128` fresh local roots from seeds `923000000*` (not official seeds), `16`
  paired proxy worlds per root (seed base `923100000`), current champion
  `SearchAgent` configuration as control, candidate pool top-6 equity plus
  control if absent.
- Guard rule declared before the run: model top candidate replaces the champion
  only if its raw score is at least the champion move's raw score.
- Result:
  - Guarded changes: `44/128`; paired proxy MP delta **`+0.00610`**, bootstrap
    95% CI **`[-0.00293, +0.01733]`** (SE `.00528`). Among the `44` changed
    roots: 9 positive, 8 negative, 27 tied on the proxy grid.
  - Unguarded changes: `80/128`; MP delta **`-0.00488`**,
    CI `[-0.01782, +0.00928]`.
  - Fresh model-vs-proxy Spearman `.096`; pairwise accuracy `.610` over `415`
    decisive pairs.
  - Clock: model install overhead mean `8.55 ms`, p95 `17.92 ms`, max
    `143.79 ms`; including champion control, total decision wall mean
    `55.52 ms`, p95 `164.79 ms`, max `316.42 ms`; `0/128` over `2,000 ms`.

The candidate-value ranker is clock-safe, but the fresh paired probe does not
show a clear edge over the champion: the guarded CI crosses zero and unguarded
selection is negative. The internal ranking improvement did not transfer to
fresh roots. Close this action integration; keep defaults unchanged and do not
reserve official seeds.

## Artifacts

- `PREMOVE_PAIRWISE_V2_VALUE_2026-12-27.json` (combined summary)
- `premove_pairwise_v2_train.json`, `premove_pairwise_v2_probe.json`
- `premove_model/premove_pairwise_v2_mlp32.pt`, `_linear.pt`, `_mlp64.pt`
- `docs/research/tools/premove_pairwise_v2_train.py`, `premove_pairwise_v2_probe.py`
- `PREMOVE_AFTERSTATE_AND_PAIRWISE_VALUE_2026-12-27.json`,
  `PREMOVE_AFTERSTATE_ACTION_48_2026-12-27.json`,
  `PREMOVE_PAIRWISE_ACTION_48_2026-12-27.json`,
  `premove_model/premove_afterstate_mlp32.pt`
- `docs/research/tools/premove_afterstate_value_probe.py`,
  `premove_afterstate_action_probe.py`, `premove_pairwise_action_probe.py`
