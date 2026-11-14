# M496 ? fresh 40-pair Macondo transformer-model replication

Preregistered after M487's 10-pair model comparison was inconclusive. M496 increases independent paired sample size; same opponent algorithms and EX-182 court, with no data reuse.

## Hypothesis

Against fixed EX-182, Macondo v0.13.9 `FAST_ML_BOT` using `macondo-tf-selfplay` will be harder for Mitsake than `macondo-tf`, as suggested by upstream self-play head-to-head results. Primary prediction: negative paired value of `selfplay Mitsake spread - default Mitsake spread`. This tests opponent transfer, not either model's universal rating.

## Frozen design

- Mitsake: same EX-182 court as M487/M485: 12 candidates, eight depth-2 trials, 1,200ms cap, `equity_score_union`, max-score reply, legacy transition/utility, uniform rack model/allocation, spread objective, exact endgame threshold 6, sacrifice guard on.
- Arm A: Macondo v0.13.9 NWL23 `FAST_ML_BOT`, `macondo-tf`.
- Arm B: same release/runtime/helper/config, `macondo-tf-selfplay`.
- Forty common fresh seeds 20268358?20268397; both arms once per seed with identical alternating seats (80 games). No M487 or M495 seed reused.
- CPU ONNX Runtime 1.29.1; total cap 14,400s; no retries, substitutions, or replacements. Freeze both model files and inputs before collection.

## Primary analysis and integrity

Per seed `d = Mitsake spread (selfplay) - Mitsake spread (default)`. Primary mean paired d and two-sided 95% paired t interval (df=39). Selfplay is measurably tougher only if mean <0 and interval upper <0; default is measurably tougher only if mean >0 and interval lower >0; otherwise inconclusive. Secondary: per-arm mean/spread/win rate, seat effects, completion, model identity and decision wall time. Any invalid move, missing model, truncated game, wrong model/version/seed, or cap breach retires the full seed block. No official promotion/default/champion implications.

## Reproduction

From `mitsake/`, run EX043 twice with base seed 20268358 and 40 games per arm, IDs `M-496-default` and `M-496-selfplay`, using M487 EX-182 flags/environment. Set `MACONDO_TRITON_MODEL_NAME=macondo-tf` for Arm A and `macondo-tf-selfplay` for Arm B; keep all other configuration fixed and write separate result/turn files.
