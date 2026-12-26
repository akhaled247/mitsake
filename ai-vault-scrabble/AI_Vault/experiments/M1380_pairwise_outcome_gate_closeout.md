# M1380 closeout — pairwise terminal gate did not advance

## Question and frozen procedure

Could a fixed, antisymmetric ridge gate trained on M1379's direct terminal pair labels decide when to use the M1375 teacher move instead of static rank one? The 90-feature model used fixed ridge lambda 1, no intercept or sweep, and selected the teacher only for predicted delta >0. The model and analysis procedure were frozen before the outcome-blind pilot and fresh confirmation. No production policy or champion default was changed.

## Evidence

The 1,344-root M1379 training replay matched all logged public roots and both action IDs. It contained 101 positive and 101 negative nonzero match-point labels. Training RMSE was 0.3669 and the gate selected teacher on 26.6% of training roots; these are fit diagnostics only.

The excluded activation smoke (seed 137999998) reproduced a legal public root, built 90 features, passed exact pair-swap antisymmetry, and took 53.8 ms for root choice. It did not change the teacher action and opened no terminal result.

The outcome-blind 24-root pilot passed: 8/24 gate changes (33.3%), p95 145.9 ms, max 147.6 ms. Public-root overlap with the M1379 training roots and M1373 boards was zero.

The fresh confirmation completed 1,344/1,344 roots. The locked gate changed 370 actions (27.53%). Baseline W-D-L was 755-4-585; gate W-D-L was 762-2-580. Gate-minus-baseline match points were +0.004464/root, with the preregistered 20,000-resample seed-cluster bootstrap 95% CI [-0.010789,+0.020089]. Mean spread delta was +1.476 points/root. Transitions were 59 L→W, 53 W→L, 1 D→W, 1 D→L; all other outcomes remained in category.

The ungated teacher diagnostic was +0.011905 MP/root. The gate’s registered advance rule required at least 5% changes, at least +0.02 MP/root, and a CI lower bound above zero. Only the action-change criterion passed; the point estimate and interval both failed. Reject this learned gate and stop this route without tuning or an external panel.

Gate root-decision latency p50/p95/max was 81.1/150.6/495.0 ms. In the registered one-root policy-substitution continuation, mean chooser total was 175.8 ms baseline and 255.9 ms gated (+80.1 ms); p95 was 267.7/381.6 ms. This is local fixed-continuation evidence, not full-game or serious-opponent strength evidence.

## Integrity and artifacts

All 1,344 confirmation action rows were written before terminal scoring. Root hashes were unique, with zero overlap against M1379 training roots and zero public-board overlap against 242,236 M1373 train/validation/heldout boards. Independent recomputation from the durable progress rows reproduced the mean, bootstrap interval, WDL transitions, spread and time delta. All frozen input hashes and the fitted model hash matched. No official benchmark seeds were used, and terminal records contain no hidden tile assignments.

Artifacts: `M1380_pairwise_outcome_gate_preregistration.md`, `M1380_source_freeze.json`, `M1380_smoke.json`, `M1380_training_rows.jsonl`, `M1380_pairwise_gate_model.json`, `M1380_pilot.json`, `M1380_pilot_actions_locked.json`, `M1380_confirm_actions_locked.json`, `M1380_confirm_progress.jsonl`, `M1380_confirm.json`, and `mitsake/scripts/m1380_pairwise_outcome_gate.py`.
