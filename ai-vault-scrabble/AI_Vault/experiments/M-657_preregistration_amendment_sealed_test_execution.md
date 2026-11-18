# M657 preregistration amendment: sealed test execution boundary

**Date:** 2026-11-15. **Status:** precollection amendment, made before implementation freeze, game collection, training, or held-out label access. This amendment changes execution sequencing only; the registered model, data split, thresholds, sample counts, target definitions, metrics, and interpretation rules are unchanged.

The frozen workflow uses two sequential, separately cleaned Colab T4 jobs:

1. **Training job:** receives only training and validation datasets plus trainer source; it cannot read the test raw logs, test features, test labels, or test game summaries. The 3,600-second preregistered training cap and resource gates apply unchanged. It returns all six checkpoints, training output, and logs.
2. **Held-out job:** only after the returned checkpoint hashes and all implementation/analysis hashes have been written into and locally verified against `M-657_model_freeze.json` with status `FROZEN_BEFORE_TEST_LABEL_ACCESS` may the test builder read the test logs. The test dataset and frozen checkpoints are then run once on a T4 for inference only, with a 900-second cap. No fitting, checkpoint selection, calibration, feature changes, or rerun is allowed in this job.

The second allocation is required to keep test labels inaccessible to the trainer and to evaluate held-out positions using the preregistered accelerator. If the held-out T4 cannot be allocated or the 900-second cap expires, preserve the frozen model and test-access state; report the evaluation as unavailable/incomplete, do not substitute CPU or another accelerator, and do not retry or claim a test result. Resource feasibility is decided from the first job only; held-out completion does not change its gates.
