# TEMPO-123 premium first-use survival pricing: local screen (gate failed, closed)

**Tree node:** TEMPO-123 (parent A123); local development only; default-off;
no official seeds, promotion, defaults, or strength claim. **Net multiplier
and transfer gates passed, but MP failed versus native; route closed without
integration.**

Mechanistic estimator: multiplier tier points DL1/TL3/DW2/TW4; candidate value
`static_equity(a) + E[discounted_net_multiplier]` over four plies in common
public worlds (ply weights 1.0/0.9/0.7/0.6 survival depreciation).

Transfer (40 fresh static games `1374365001-1374365040`, 120 snapshots):
mechanistic MSE **6.3413** / MAE **2.0076** vs persistent-inventory MSE
**25.7583** / MAE **4.3417**; F **4.0620** → PASS >1.

Holdout: 60 fresh roots `1374354001-1374355200` (observed valid seed range
`1374354015-1374354482`; prefixes `(3,5,7,9,11,13)`, bag>=20, exposed premium
mean 9.55), 12 selection worlds/root `1374360001-1374360720`, 16 evaluation
worlds/root `1374370001-1374370960`, native seeds `1374380001-1374380060`.

- Net multiplier points (4 plies): candidate **+0.7167**, static control
  **-0.4031** (gain **+1.1198**, gate >=+1.0 PASS); native **-0.0938**.
  Actor multiplier points candidate **6.8323** vs control **5.9698** (PASS).
- Eval MP: candidate **0.38229**, static control **0.38958**, native
  **0.39375**. Candidate − native **-0.01146**, CI **[-0.03906,+0.01510]**
  (both MP gates FAIL).
- Eval spread candidate **-28.3667** vs control **-28.9917** vs native
  **-29.6271** (descriptive). Switches vs control 23/60, vs native 33/60;
  leave bands roots low/mid/high = 9/46/5; all 60 roots complete; select mean
  4.02 s / max 9.00 s (8 workers); no integration, parity/clock claim, or
  default change.

Evidence: `TEMPO123_PREMIUM_PREREG_2026-12-28.md`,
`TEMPO123_HOLDOUT_RESULTS_2026-12-28.json`,
`docs/research/discovery/tools/tempo123_premium.py`.
