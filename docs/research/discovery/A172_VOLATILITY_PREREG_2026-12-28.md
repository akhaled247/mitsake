# A172 state-dependent volatility: preregistration

**Tree node:** A172 (parent ROOT), exclusive experiment-tree queue.
**Stage:** ROOT H local development only; default-off; fresh local nonofficial
seeds; no official blocks, promotion, defaults, or strength claim. Frozen
before A172 outcomes.

## Mechanism (frozen)

State-dependent future-swing volatility model on 300 fresh static-equity
training games `9950000001-9950000300`. At post-reply actor states
(history>=2, bag>=8), target `future_delta = final_margin - current_margin`.
Ridge alpha=10 mean model on 3 baseline public features
(margin/50, sqrt(unseen)/10, product). Control volatility ridge predicts
`abs(future_delta)` from bag/unseen-only features
(sqrt(unseen)/10, square, bag/100). Candidate volatility ridge adds open
premium-square counts (DL/TL/DW/TW total, open TW, open DW), board tiles,
unseen tiles, distinct rack letters, blanks, vowels, high tiles, and history
length. Predicted sigma = max(5, predicted_abs / 0.79788456).

Calibration on 120 fresh games `9950100001-9950100120` in the same state
filter: nominal 80% interval around predicted mean future delta using
`±1.2815516*sigma`; coverage error = `|empirical_coverage - 0.80|`; gate
candidate coverage error < control. Root selection on 60 fresh roots
`9950200001-9950200240` (first60 valid; static prefix plies 3,5,7,9,11,13;
bag>=20, >=2 guard-feasible support actions): guard-feasible top-six actions
evaluated by mean candidate win probability `sigmoid(1.702*(margin+mean_delta)/
sigma)` over 12 coherent selection worlds after candidate/refill/opponent
max-score reply (`9950300001+root*12+w`). Controls static-equity top and native
champion seeds `9950500001-9950500060`; evaluation worlds 16/root
`9950400001+root*16+w` under static continuation. Gate: candidate coverage
error lower than control; candidate eval MP > native with paired root-cluster
bootstrap 95% CI lower>0 (seed `9950600001`). Report coverage/width/Brier,
spread/MP, switches, timing; if gates pass add default-off
`SearchAgent(a172_state_volatility=True)` parity/clock tests; else close.

Seed bands exact-boundary checked before prereg: train
`9950000001-9950000300`; calib `9950100001-9950100120`; roots
`9950200001-9950200240`; selection `9950300001-9950300720`; eval
`9950400001-9950400960`; native `9950500001-9950500060`; bootstrap
`9950600001`.
