# M497 ? paired Macondo transformer models, fresh corrected runtime block

Preregistered after M496's first-game runtime failure. This repeats the same scientific comparison on fresh seeds with the frozen CPU ONNX Runtime explicitly configured.

## Hypothesis

Against fixed EX-182, Macondo v0.13.9 `FAST_ML_BOT` using `macondo-tf-selfplay` will be harder for Mitsake than `macondo-tf`, as suggested by upstream head-to-head results. Primary prediction: negative paired value `selfplay spread - default spread`. M487 was inconclusive at 10 pairs; M496 produced no completed game and is not data.

## Frozen design

- Mitsake: M487 EX-182 court: 12 candidates, eight depth-2 trials, 1,200ms cap, `equity_score_union`, max-score reply, legacy transition/utility, uniform rack model/allocation, spread objective, exact endgame threshold 6, sacrifice guard on.
- Arm A: Macondo v0.13.9 NWL23 `FAST_ML_BOT`, `macondo-tf`.
- Arm B: same release/runtime/helper/config, `macondo-tf-selfplay`.
- Forty common fresh seeds 20268398?20268437; both arms once per seed with identical alternating seats (80 games). Neither M487 nor retired M496 seeds are reused.
- CPU ONNX Runtime 1.29.1. Explicitly set `MACONDO_ONNX_RUNTIME_LIB=C:/GitHub/scrabble/.tools/onnxruntime-v1.29.1/onnxruntime-win-x64-1.29.1/lib/onnxruntime.dll`. Keep the same Macondo model files, seeded helper and other M487 environment settings. Total wall cap 14,400s; no retries, substitutions, or replacements.

## Primary analysis and integrity

For each seed compute `d = Mitsake spread (selfplay) - Mitsake spread (default)`. Primary mean paired d and two-sided 95% paired t interval (df=39). Selfplay is measurably tougher only if mean <0 and interval upper <0; default is measurably tougher only if mean >0 and interval lower >0; otherwise inconclusive. Secondary: per-arm means, wins, seat effects, validity and per-agent timing. Any invalid move, missing model/runtime, truncation, wrong model/version/seed or cap breach retires the full seed block. No official promotion/default/champion implications.

## Reproduction

From `mitsake/`, run EX043 twice with base seed 20268398 and 40 games per arm, IDs `M-497-default` and `M-497-selfplay`, using M487 EX-182 flags/environment. Set `MACONDO_TRITON_MODEL_NAME` to the arm's model and explicitly set `MACONDO_ONNX_RUNTIME_LIB` to the pinned DLL in both invocations. Keep other configuration fixed; save separate result and turn files.
