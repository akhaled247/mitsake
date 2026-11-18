# M664 disposition

**Date:** 2026-11-16  
**Primary family:** Evaluation, utility, learned value models  
**Family streak:** Evaluation 1  
**Status:** Valid completed predictive study; preregistered adequacy gate failed.

## Result

The corrected M664 parser/replay passed integrity on all training (10,000 games/229,165 turns), retry-validation (300 games/6,895 turns), and sealed-test (300 games/6,901 turns) cohorts. The initial validation block 20294128-20294427 is retired after the pre-target parser failure and is excluded from all model use. Fresh validation 20294728-20295027 was frozen and used. Test 20294428-20294727 remained disjoint and sealed through checkpoint, metric and raw-input freezes.

On test, factorized model game-weighted NLL was 0.500253 versus 0.514369 for the registered baseline. Baseline-minus-treatment improvement was **+0.014116 nats/decision** (paired game-cluster bootstrap 95% CI **[+0.002503,+0.025346]**, 10,000 reps, seed 6645001). The CI excludes zero, but the point estimate missed the required +0.02 threshold; therefore the frozen predictive adequacy gate **failed**. Accuracy was 0.7541 vs 0.7468 and Brier 0.32439 vs 0.33601, secondary only. Memory passed at 852,164,608 bytes; observed-action p95/max latency was 5.568/21.403 ms. A report-rendering mistake is corrected in `M-664_report_correction.md`; machine JSON is authoritative.

Interpretation: selected logged-action terminal outcomes contain signal beyond the four-feature score/phase baseline on these HASTY_BOT cohorts, but the registered minimum improvement was not reached. This is not counterfactual move-value evidence, does not authorize move ranking, and is not strength evidence. No test-set tuning, default, champion, or EX-182 change.

## Frozen artifacts and reproduction

- Machine test result: `experiments/M-664_test_analysis.json`; report: `experiments/M-664_outcome_supervised_value_results.md`.
- Model training result/checkpoint: `experiments/M-664_training_results.json`; selected checkpoint `experiments/M-664_checkpoints/M664_init66403_best.pt` (seed 66403, epoch 7).
- Data and freeze manifests: `experiments/M-664_retry1_data/`; implementation and runtime hashes are in `implementation_freeze.json`. Training took 5,428.54 seconds on CPU.
- Corrected focused test command: `python -m pytest mitsake/tests/test_m664_outcome_data.py mitsake/tests/test_m664_outcome_trainer.py mitsake/tests/test_m664_protocol.py mitsake/tests/test_m664_test_analysis.py -q` (31 passed before source freeze).
- The frozen test analysis was invoked once with `python -m scripts.m664_test_analysis --test-data ../ai-vault-scrabble/AI_Vault/experiments/M-664_retry1_data/test.npz --test-freeze ../ai-vault-scrabble/AI_Vault/experiments/M-664_retry1_data/test_freeze.json --input-freeze ../ai-vault-scrabble/AI_Vault/experiments/M-664_retry1_data/test_input_freeze.json` from `mitsake/`.

## Failure learning and next route

The predictive effect is real enough to motivate new mechanisms, but not enough to justify another test-set-selected evaluator tweak. The key limitation is structural: outcome labels describe the behavior trajectory of the logging policy and provide no observed counterfactual for alternate moves. Retire M664's fixed model/target/threshold combination; do not rerun it on these cohorts. The next three-family slate selects a Search-structure study that tests a separate exact endgame mechanism. M665 is only a preregistration route; any strength claim still requires the frozen EX-182 court.
