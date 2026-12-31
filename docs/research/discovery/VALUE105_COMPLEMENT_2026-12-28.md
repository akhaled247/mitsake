# VALUE-105 kept-pair complement loss: local screen (gate failed, closed)

**Tree node:** VALUE-105 (parent A105); local development only; default-off;
no official seeds, promotion, defaults, or strength claim. **All prediction
gates failed; policy stage not run; route closed.**

300 fresh randomized guarded-policy games `1260000001-1260000300` (4,931
states, 4,620 logged decisions, 2,470 randomized with propensities). Candidate
adds shrunk centered pair × unseen-supply interactions to the marginal
pair+supply model; calibration 120 fresh static games
`1260100001-1260100120` (2,016 states):

- Global MAE candidate **57.86994** vs control **57.86893** (delta +0.00101 CI
  [-0.00154,+0.00360]; retained A105 gate FAIL);
- Within-pair error low supply: candidate **37.9170** vs control **37.9041**
  (reduction -0.034%; gate >=3%; FAIL); high supply: **60.9542** vs **60.9535**
  (reduction -0.001%; FAIL);
- Transfer F **-0.00016** (gate >0; FAIL).

No policy root evaluation, integration, parity/clock claim, or default change.

Evidence: `VALUE105_COMPLEMENT_PREREG_2026-12-28.md`,
`VALUE105_MODEL_FREEZE_2026-12-28.json`,
`VALUE105_TRAINING_EVIDENCE_2026-12-28.json`,
`VALUE105_COMPLEMENT_WEIGHTS_2026-12-28.json`,
`VALUE105_HOLDOUT_RESULTS_2026-12-28.json`,
`docs/research/discovery/tools/value105_complement.py`.
