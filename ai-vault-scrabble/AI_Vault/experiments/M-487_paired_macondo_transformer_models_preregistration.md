# M487 — paired comparison of Macondo's transformer models

**Registered before collection.** Exploratory opponent-model study; not an official Macondo ladder result, promotion panel, or Mitsake strength claim.

## Source-derived hypothesis

Macondo v0.13.9 ships `macondo-tf` and `macondo-tf-selfplay`. The author's report says the self-play model scores lower against HastyBot than the default, but beats the default and HastyBot-trained control head-to-head. That reversal suggests opponent-specific exploitation: the default may be especially good at exploiting HastyBot, while the self-play model may generalize better to other strong opponents.

**Falsifiable prediction:** against the fixed Mitsake EX-182 policy, the self-play model will achieve a lower Mitsake score spread than the default model. The primary paired effect is `spread(Mitsake vs selfplay) - spread(Mitsake vs default)` on common tile seeds. Predict a negative mean. A positive paired interval would falsify this direction for Mitsake; an interval spanning zero leaves the transfer unsupported.

Sources: Macondo v0.13.9 release/tag commit `8a2a24b`, PR #535, and Del Solar's 2026-10-18 report. The upstream results motivate this test but do not count as independent evidence here. Use both shipped model artifacts only as opponent-only external assets; do not copy model weights or Macondo implementation into Mitsake.

## Design

- **Mitsake is fixed:** Rust EX-182 court, same as M485/M486 (12 candidates, eight requested depth-2 trials, 1,200 ms cap, `equity_score_union`, max-score reply, legacy transition/utility, uniform rack model and allocation, spread objective, exact endgame threshold 6, score-sacrifice guard enabled).
- **Arm A:** Macondo v0.13.9 `FAST_ML_BOT`, model `macondo-tf`.
- **Arm B:** Macondo v0.13.9 `FAST_ML_BOT`, model `macondo-tf-selfplay`.
- Both arms use NWL23, CPU ONNX Runtime 1.29.1, the same seeded helper, and identical config except the model name. Each arm gets the same ten fresh game seeds `20268213-20268222`; the panel alternates seats by game index, so each model has the same seed and seat assignment. Total: twenty games. Run one arm per panel invocation; default model first, self-play second.
- Total wall cap: 14,400 seconds. No retries, substitutions, or replacements. Record end-to-end decision-time distributions for both agents and each model.
- Freeze both model files/configs, Macondo executable/data, ONNX Runtime, helper, panel and engine files, lexicon, seeds, and analysis recipe in `M-487_implementation_freeze.json` before collection.

## Analysis

- **Primary:** mean paired seed-level difference `selfplay spread - default spread`; two-sided 95% paired t interval (df=9).
- **Model comparison classification:** self-play is measurably tougher to Mitsake only if paired mean <0 and the interval upper endpoint <0. Default is measurably tougher only if paired mean >0 and the interval lower endpoint >0. Otherwise the model effect is inconclusive.
- **Secondary:** each model's mean Mitsake spread and 95% t interval; game win/draw/loss and score rate; seed-level pairs; seat-stratified spreads; valid completion; per-agent decision-time median/p90/max.
- No threshold tuning, result filtering, or opponent/configuration change after data collection. A bad action, model-load failure, seed mismatch, truncated game, or cap breach invalidates strength interpretation and retires the whole block.

## Reproduction

From `mitsake/`, run `scripts/ex043_macondo_panel.py` twice using the EX-182 arguments recorded in M485. For Arm A set `MACONDO_TRITON_MODEL_NAME=macondo-tf` and `EX043_OPPONENT_VERSION=v0.13.9+NWL23+macondo-tf+onnxruntime-1.29.1`; use `--experiment-id M-487-default --base-seed 20268213 --games 10`. For Arm B set `MACONDO_TRITON_MODEL_NAME=macondo-tf-selfplay` and the corresponding version string; use `--experiment-id M-487-selfplay --base-seed 20268213 --games 10`. Write distinct JSON and JSONL outputs in the M487 experiment directory. Keep the shared CGP master seed and all other environment/search values identical.
