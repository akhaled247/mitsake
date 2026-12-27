# M1486 closeout: zero-shot M1373 WDL validation gate failed on Brier

**Status: CLOSED / COMPONENT GATE FAILED / NO OFFICIAL SEEDS.** Retrospective
validation of the frozen M1373 candidate WDL model on M1476 Macondo control
states; no retraining, engine/default change, or strength claim.

- Model `M1373_models/candidate.pt` hash matched
  `5b6e44851f1f50d03424999c85c7f9a26e39b9ca556edbf78d47998951143f31`; input turns
  hash `08665397cb8db7c6b28c9b430225712526f3a77d41ce8ccdd42ab81ec31a63d4`.
- 2,412 Search decisions; **2,212 eligible rows** with a subsequent Search
  decision (whose public rack supplies the exact post-action/post-refill
  rack); 200 skipped as last-Search-decision; owner-map reconstruction errors
  **0**; 200 games covered.
- Frozen-model metrics: mean WDL logloss **0.5451**, accuracy **0.7319**,
  mean Brier **0.3500**; class counts loss/draw/win 1236/10/966; mean predicted
  probabilities 0.539/0.005/0.456. Constant-prior logloss 0.7114, Brier 0.4970.
- Preregistered component gate required logloss <0.60, accuracy >0.65, and
  Brier <0.22. Logloss and accuracy passed; **Brier failed**. Therefore the
  frozen model is not advanced as an evaluator component on this cohort; no
  retraining, default change, official seed reservation, or strength claim.
  Its lower logloss/accuracy than constant prior is recorded as descriptive
  evidence of signal only.

Artifacts: `M1486_m1373_zero_shot_macondo_preregistration.md`,
`M1486_zero_shot_validation.json`, and
`mitsake/scripts/m1486_m1373_zero_shot_validation.py`.
