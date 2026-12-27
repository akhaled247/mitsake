# Pre-move public residual value model and action-level probes (2026-12-27)

**Stage:** exploration / mechanism development. Public archived/self-play data
only; no official seeds, external games, engine/default changes, or strength
claims.

## Mechanism and calibration result

A compact 22-feature pre-move residual model was trained on the existing frozen
M1373 self-play train partition (8,000 games; 196,346 pre-move public rows) to
predict final actor WDL. The model is an offset model: baseline probabilities
for final spread are a normal distribution with mean = current actor margin and
SD `25*sqrt(1+bag/8)` (draw in `[-0.5,+0.5]`); a small residual MLP (22→32→3,
weights `premove_model/premove_mlp32.pt`, SHA-256
`c844fea7e22e7e64ccf3768ea6e314407674724aa4db0ca900e33e76b209ccf3`) learns
log-probability corrections from public pre-move features: score margin/bag
phase, rack face/KLV leave value, blanks/S/vowels/distinct letters, board
occupancy, anchors, open premium squares, and row/column coverage.

Pre-move state reconstruction was checked against the M1373 schema: rack
identity matches the player's previous post-refill rack in all checked rows
(except exchange rows handled explicitly); no future board/move/outcome is in
the input features.

### Calibration on heldout self-play and external Macondo controls

| Dataset / stratum | Rows | Baseline Brier / logloss / acc | Residual model Brier / logloss / acc | Delta Brier [95% seed-cluster CI] | Delta logloss [95% CI] |
|---|---:|---|---|---|---|
| M1373 validation | 24425 | .34193 / .51942 / .73003 | .31630 / .47884 / .75357 | -.02564 [-.02812, -.02320] | -.04059 [-.04573, -.03562] |
| M1373 heldout | 24562 | .33384 / .51284 / .73626 | .31131 / .47862 / .76191 | -.02253 [-.02489, -.02026] | -.03421 [-.03881, -.02982] |
| External M1474 | 1461 | .29272 / .44820 / .78166 | .28007 / .42514 / .78303 | -.01265 [-.03705, +.01136] | -.02305 [-.05936, +.01017] |
| External M1475 | 1458 | .29694 / .48586 / .78601 | .29021 / .46511 / .79150 | -.00672 [-.02906, +.01484] | -.02012 [-.05648, +.01306] |
| External M1476 | 2412 | .34999 / .55824 / .73176 | .34560 / .54751 / .72886 | -.00440 [-.02209, +.01337] | -.01068 [-.03934, +.01818] |
| External all | 5331 | .31979 / .50829 / .76027 | .31249 / .49164 / .76083 | -.00729 [-.01926, +.00450] | -.01665 [-.03565, +.00194] |
| **External bag 1–14** | **883** | .23079 / .45017 / .84371 | **.21224 / .38876 / .86297** | **-.01855 [-.03482, -.00335]** | **-.06141 [-.10101, -.02634]** |
| External bag 1–6 | 427 | .22145 / .47014 / .85246 | .19899 / .39251 / .88525 | -.02246 [-.04215, -.00406] | -.07763 [-.12796, -.03382] |
| External bag 7–14 | 456 | .23954 / .43153 / .83553 | .22465 / .38531 / .83882 | -.01489 [-.03211, +.00135] | -.04622 [-.08143, -.01441] |
| External bag 31+ | 2955 | .39968 / .62688 / .66024 | .39789 / .62482 / .65127 | -.00180 [-.01625, +.01237] | -.00206 [-.01975, +.01524] |

The residual model adds clear late-game calibration signal beyond score and bag,
with the strongest and cluster-CI-separated improvement at bag 1–14 (and
bag 1–6); early-game bag 31+ shows essentially no signal. The external
cohorts were not used for training or model selection. Calibration is not
action strength.

## Fresh local action-level probes (negative)

All action probes used fresh disjoint local nonofficial seeds and GreedyAgent
public-prefix roots, not official or archived game seeds. They compared a
model-guided candidate against the champion action with the same paired
terminal continuation proxy (`m1381.terminal.make_world` / `finish`, 8 worlds
per root unless noted), and a raw-score guard preserving the champion when the
model choice scored lower.

| Probe | Roots / bag | Selection | Changed (guarded / unguarded) | Guarded proxy MP delta [95% CI] | Guarded spread delta [95% CI] |
|---|---:|---|---:|---|---|
| Leaf after max-score opponent reply (4 selection worlds) | 96 / 1–14 | 6 candidates; model leaf WDL after one reply | 31 / 67 | +.00065 [-.01302, +.01563] | +.337 [-1.708, +2.487] |
| Same leaf, bag 1–6 | 96 / 1–6 | 4 selection worlds | 27 / 63 | -.00456 [-.01823, +.01107] | +.266 [-1.620, +2.164] |
| Same leaf, high precision | 48 / 1–6 | **32** selection worlds, 12 proxy worlds | 9 / 31 | -.00260 [-.01649, +.00868] | — |
| Opponent-perspective afterstate | 128 / 1–6 | 16 worlds; no reply simulation | 4 / 123 | .00000 [0, 0] | +.347 [-.071, +.895] |

Additional diagnostics:
- In the 48-root high-precision leaf probe, mean per-root Spearman correlation
  between model candidate values and proxy candidate values was only **0.104**;
  pairwise preference accuracy (proxy gap ≥1.5/12 world) was **0.579**
  (164 pairs), and only 9 guarded decisions changed.
- In the afterstate probe, unguarded model selection changed **123/128** roots
  and was significantly worse: proxy MP **-.03516** CI `[-.05816, -.01416]`,
  spread **-6.68** CI `[-9.87, -3.52]`. Guarding restored MP zero because only
  4 changes survived raw-score preservation.
- Selection walls: leaf bag1–6 mean 209 ms, p95 426 ms, max 1,431 ms;
  afterstate mean 184 ms, p95 358 ms, max 1,959 ms.

Conclusion: the new pre-move residual model is a real calibration improvement
over the score+bag baseline in late game, but these two simple public action
integrations do **not** beat the champion on fresh proxy checks, and the model
appears to overvalue lower-scoring board/leave patterns under the action
objective. No engine integration, default change, official seeds, or strength
claim follows. A future attempt would need an action-level representation/training
objective (for example, explicitly conditioning on our leave and a sampled
opponent rack, or optimizing pairwise candidate value) validated on fresh roots
before any broader panel.

## Both-rack conditioned follow-up (negative action transfer)

A 30-feature follow-up adds non-actor rack features (KLV leave, face, blanks,
S, vowels, distinct; plus own-minus-other leave/face) to the same residual MLP
on M1373 train rows with both racks reconstructible (188,346 rows; first row of
each game skipped because opponent rack is unavailable). Internal calibration
improves further: M1373 heldout baseline Brier `.32662` / logloss `.50419`, model
`.29736` / `.46022`; validation `.33510` / `.51141` → `.29905` / `.45658`.

Fresh local bag 1–6 action probes with this both-rack model:
- Leaf after max-score reply, 64 roots, 32 selection worlds / 12 proxy worlds:
  guarded changes **17/64**, unguarded **37/64**; guarded proxy MP delta
  **+0.00716** CI `[-0.00911, +0.02539]`; unguarded **+0.00130** CI
  `[-0.02018, +0.02409]`; model-vs-proxy Spearman **0.179**, pairwise accuracy
  **0.629** (221 pairs). Selection wall mean **675.6 ms**, p95 **1,306 ms**,
  max **3,817 ms** (clock risk at 32 worlds).
- Opponent-perspective afterstate, 64 roots, 16 worlds: guarded changes
  **3/64**, unguarded **63/64**; guarded proxy MP **-0.00195** CI
  `[-0.00586, 0.0]`; unguarded **-0.02246** CI `[-0.05566, +0.00781]`;
  Spearman **-0.095**, pairwise accuracy **0.440**.

Even with both racks visible in each sampled world, the model gives only a
weak, non-significant action-ranking edge in the best leaf probe (CI crosses
zero) and fails afterstate ranking; it also violates the 2 s clock at the tail
with 32 worlds. These action integrations are closed; no engine integration,
default change, official seeds, or strength claim follows.

Artifacts:
- `PREMOVE_RESIDUAL_VALUE_2026-12-27.json`
- `PREMOVE_BOTH_VALUE_2026-12-27.json`
- `PREMOVE_BOTH_ACTION_LEAF_64_2026-12-27.json`
- `PREMOVE_BOTH_ACTION_AFTERSTATE_64_2026-12-27.json`
- `premove_model/premove_both_mlp32.pt`
- both-rack scripts `premove_both_value_probe.py`, `premove_both_action_probe.py`
- `PREMOVE_ACTION_LEAF_BAG1_14_96_2026-12-27.json`
- `PREMOVE_ACTION_LEAF_BAG1_6_96_2026-12-27.json`
- `PREMOVE_ACTION_LEAF_DISCRIMINATION_48_2026-12-27.json`
- `PREMOVE_ACTION_AFTERSTATE_128_2026-12-27.json`
- `premove_model/premove_mlp32.pt`
- scripts under `docs/research/tools/premove_*.py`
