# VALUE-103 remaining-margin quantiles: local screen (gate failed, closed)

**Tree node:** VALUE-103 (parent A103); local development only; default-off;
no official seeds, promotion, defaults, or strength claim. **Calibration CRPS
failed and the frozen policy root band was insufficient (44/80); route closed
without extending the post-outcome band.**

300 fresh randomized guarded-policy games `1230000001-1230000300` (4,615
decisions logged, 2,498 randomized with propensities); remaining-margin
monotone quantiles at taus {0.10,0.25,0.50,0.75,0.90} conditional on A103's 13
features plus open-lane count and leave×lane interaction. Calibration on 120
fresh games `1230100001-1230100120` (1,982 states):
- CRPS proxy control **39.49934**, candidate **39.52144**, common-shape shifted
  mean **39.43901**; candidate−control **+0.02210** CI
  **[-0.01429,+0.06030]** (FAIL lower); relative reduction **-0.056%**
  (FAIL); reduction vs common shape **-0.209%** (gate >=3%; FAIL);
- transfer F **-0.845** (gate >0; FAIL).

Policy roots over frozen band `1230200001-1230200080` yielded **44/80** valid
roots, so preregistered root MP gates were not evaluated; the frozen band was
not extended. No integration, parity/clock claim, or default change.

Evidence: `VALUE103_QUANTILE_PREREG_2026-12-28.md`,
`VALUE103_MODEL_FREEZE_2026-12-28.json`,
`VALUE103_TRAINING_EVIDENCE_2026-12-28.json`,
`VALUE103_QUANTILE_WEIGHTS_2026-12-28.json`,
`VALUE103_HOLDOUT_RESULTS_2026-12-28.json`,
`docs/research/discovery/tools/value103_quantile.py`.
