# M498 ? paired Macondo transformer models with verified ONNX runtime binding

Preregistered after M496/M497 runtime setup failures. Those seed blocks are retired and contain no completed games. A standalone config probe verified the exact environment variable that resolves the frozen ONNX Runtime 1.29.1 DLL. M498 uses fresh seeds.

## Hypothesis

Against fixed EX-182, Macondo v0.13.9 `FAST_ML_BOT` using `macondo-tf-selfplay` will be harder for Mitsake than `macondo-tf`, as suggested by upstream head-to-head results. Primary prediction: negative paired value `selfplay spread - default spread`. M487 was inconclusive at 10 pairs; M496/M497 produced no completed games and are not data.

## Frozen design

- Mitsake: M487 EX-182 court: 12 candidates, eight depth-2 trials, 1,200ms cap, `equity_score_union`, max-score reply, legacy transition/utility, uniform rack model/allocation, spread objective, exact endgame threshold 6, sacrifice guard on.
- Arm A: Macondo v0.13.9 NWL23 `FAST_ML_BOT`, `macondo-tf`.
- Arm B: same release/runtime/helper/config, `macondo-tf-selfplay`.
- Forty common fresh seeds 20268438?20268477; both arms once per seed with identical alternating seats (80 games total). No seeds from M487 or retired M496/M497 are reused.
- CPU ONNX Runtime 1.29.1, explicitly bound with `MACONDO_ONNXRUNTIME_LIB=C:/GitHub/scrabble/.tools/onnxruntime-v1.29.1/onnxruntime-win-x64-1.29.1/lib/onnxruntime.dll`. This spelling was verified by standalone `config.Config.Load`; `MACONDO_ONNX_RUNTIME_LIB` is not valid for key `onnxruntime-lib`.
- Total wall cap 14,400s; no retries, substitutions, or replacements. Freeze both model files and inputs before collection.

## Primary analysis and integrity

For each seed compute `d = Mitsake spread (selfplay) - Mitsake spread (default)`. Primary mean paired d and two-sided 95% paired t interval (df=39). Selfplay is measurably tougher only if mean <0 and interval upper <0; default is measurably tougher only if mean >0 and interval lower >0; otherwise inconclusive. Any invalid move, missing model/runtime, truncation, wrong model/version/seed, or cap breach retires the full seed block. No official promotion/default/champion implications.

## Reproduction

From `mitsake/`, run EX043 twice with base seed 20268438 and 40 games per arm, IDs `M-498-default` and `M-498-selfplay`, using M487 EX-182 flags. Set `MACONDO_TRITON_MODEL_NAME` to the selected model and set verified `MACONDO_ONNXRUNTIME_LIB` in both invocations. Keep all other settings identical; save separate result and turn files.
