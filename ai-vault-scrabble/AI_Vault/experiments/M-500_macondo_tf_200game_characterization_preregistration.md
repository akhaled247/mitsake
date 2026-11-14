# M500 ? EX-182 characterization against Macondo's default transformer

Preregistered after M499 found the default `macondo-tf` model tougher for EX-182 than `macondo-tf-selfplay` on 100 paired seeds. M500 estimates the direct matchup against the tougher shipped transformer on a fresh, larger single-arm cohort. Not the official v0.13.8 ladder/promotion court.

## Question and prediction

Is Macondo v0.13.9 NWL23 `FAST_ML_BOT` with default `macondo-tf` measurably stronger than Mitsake EX-182 at matched nominal 1.2s decision contexts? M499's default arm mean was -10.53 Mitsake points/game over 100 games (normal CI [-29.27,+8.21]), inconclusive. Predict a modest negative Mitsake spread; do not change thresholds based on the result.

## Frozen comparison

- Mitsake: exact M487/M498 EX-182 court: 12 candidates, eight depth-2 trials, 1,200ms cap, `equity_score_union`, max-score reply, legacy transition/utility, uniform rack model/allocation, spread objective, exact endgame threshold 6, sacrifice guard on.
- Opponent: Macondo v0.13.9 (`8a2a24b`) NWL23 `FAST_ML_BOT`, model `macondo-tf`, CPU ONNX Runtime 1.29.1, one thread, seeded helper, verified `MACONDO_ONNXRUNTIME_LIB` binding.
- 200 fresh game seeds 20268578?20268777, alternating seats; none reused from M485?M499.
- Total wall cap 14,400s; no retries, substitutions, or replacements. Record full per-agent decision times, legal status, version and truncation.

## Primary analysis and integrity

Primary: mean Mitsake spread over 200 games with two-sided 95% t interval (df=199). Classify Macondo advantage if mean <= -8 and interval upper <0; Mitsake advantage if mean >= +8 and interval lower >0; otherwise inconclusive. Report W/D/L, per-game spreads and seat means. Any illegal move, incomplete/truncated game, model/runtime/version/seed mismatch or budget failure retires the whole block. This is an exploratory direct matchup estimate only; no promotion/default/champion change.

## Reproduction

From `mitsake/`, run EX043 with `--experiment-id M-500 --base-seed 20268578 --games 200 --macondo-opponent macondo-fast-ml`, M498's verified environment (`MACONDO_TRITON_MODEL_NAME=macondo-tf`, `MACONDO_ONNXRUNTIME_LIB` set to the pinned DLL), and unchanged EX-182 arguments. Save `M-500_turns.jsonl` and `M-500_results.json`.
