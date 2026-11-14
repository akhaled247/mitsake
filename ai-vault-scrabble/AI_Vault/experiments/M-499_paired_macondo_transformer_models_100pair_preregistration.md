# M499 ? independent 100-pair transformer-model replication

Preregistered after M498's valid 40-pair comparison remained inconclusive and differed in direction from M487. This fresh block tests whether the opponent-specific model difference is reproducible. M487 and M498 are not pooled into the primary M499 estimate.

## Hypothesis

Macondo v0.13.9 `FAST_ML_BOT` self-play model may be harder for Mitsake EX-182 than the default `macondo-tf` model, as suggested by upstream head-to-head results. Predict `selfplay spread - default spread < 0`. M498's estimate was +4.975 with paired t95 [-27.68,+37.63]; it does not support the prediction. M499 uses a larger independent sample to distinguish a substantial transferable opponent-policy effect from the noisy 10-pair M487 result.

## Frozen design

- Mitsake: EX-182 court unchanged from M498/M487: 12 candidates, eight depth-2 trials, 1,200ms cap, same evaluator, transition, rack model/allocation, spread objective and exact-endgame settings.
- Arm A: Macondo v0.13.9 NWL23 `FAST_ML_BOT`, `macondo-tf`.
- Arm B: same release/runtime/helper, `macondo-tf-selfplay`.
- 100 common fresh seeds 20268478?20268577; both arms once per seed, same alternating seat assignment (200 games). No seed overlap with M487 or M498.
- CPU ONNX Runtime 1.29.1, set `MACONDO_ONNXRUNTIME_LIB` to the frozen DLL. 14,400s total cap; no retries, replacements, or substitutions.

## Primary analysis and integrity

For each seed `d = Mitsake spread (selfplay) - Mitsake spread (default)`. Primary mean paired d and two-sided 95% paired t interval (df=99). Selfplay is measurably tougher only if mean <0 and interval upper <0; default is measurably tougher only if mean >0 and interval lower >0; otherwise inconclusive. Report per-arm W/D/L, spreads, seat checks, per-agent time, legality and completion. Any invalid move, missing runtime/model, truncated game, wrong version/seed/config, or cap breach retires the whole seed block. No pooling earlier cohorts into the primary result; no promotion/default/champion implication.

## Reproduction

From `mitsake/`, run EX043 twice with base seed 20268478 and 100 games per arm, IDs `M-499-default` and `M-499-selfplay`. Use the M498 flags/environment and verified `MACONDO_ONNXRUNTIME_LIB`, changing only model name, experiment ID and output paths.
