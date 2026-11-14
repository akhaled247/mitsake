# M505 preregistration: independent seat-assignment confirmation

## Question and hypothesis

M500's exploratory seat split was +35.02 points. M504's 100-pair same-deal estimate was +31.27, with paired t95 [-0.70,+63.24], just missing the registered lower-bound gate. Test whether Mitsake's score spread is higher when it receives seat 0 and starts than when it receives seat 1 and moves second, against the same frozen EX-182/Macondo configuration.

This estimates the combined starting-seat assignment effect, including the deterministic initial rack assigned to that seat. It does not isolate abstract move order from rack assignment and does not estimate general playing strength.

## Frozen sample and execution

- 200 fresh seed pairs, 20269178-20269377; 400 games total.
- Each pair uses one `Game.new(seed)` tile shuffle, with adjacent `game_index` parity 0 and 1 reversing the engines across seat 0 and seat 1.
- Four sequential, disjoint segments of 50 pairs / 100 games: 20269178-20269227, 20269228-20269277, 20269278-20269327, and 20269328-20269377. Each segment has separate telemetry/results files. The segment boundaries do not reset or replace any seed.
- Macondo v0.13.9 `FAST_ML_BOT`, NWL23, `macondo-tf`, CPU ONNX Runtime 1.29.1; Mitsake EX-182 settings exactly as M504.
- Bind `MACONDO_CGP_BOT_EXE` to the frozen `macondo-cgp-bot-v0.13.9-cgo-1p2.exe`, `MACONDO_DATA_PATH` to the v0.13.9 data directory, `MACONDO_ONNXRUNTIME_LIB` to the pinned DLL, `MACONDO_TRITON_MODEL_NAME=macondo-tf`, `MACONDO_BOT_DECISION_TIMEOUT_SEC=1.2`, and `MACONDO_BOT_SIM_THREADS=1` (plus `GOMAXPROCS=1`). Verify the helper and model paths before collection.
- Total collection cap 14,400 seconds across all segments. No retries, seed substitutions, or replacements. If interrupted, preserve completed games and continue only unexecuted registered seeds in a new segment output. Never replay a completed seed. Any illegal move, incomplete game, model/runtime/version mismatch, or total-cap breach retires the block without primary inference.

## Primary analysis

For every seed, compute the paired delta: Mitsake spread in the game where it starts minus spread in the game where it moves second. Primary estimate is the mean of 200 deltas, with SE and two-sided paired t95 interval (df=199). Support the seat-assignment effect in this cohort only if the lower endpoint is above zero; otherwise report inconclusive. Also report pair-average spread, per-seat means and intervals, W/D/L, seed coverage, and compute cost. Do not pool M500 or M504 and make no general strength or promotion claim.

Do not inspect interim outcome summaries. Analyze only after all four segments complete and structural coverage checks pass. The analysis script uses game-index parity so segment-local indices preserve the correct seat assignment.

## Reproduction

Run the frozen EX043 paired-seat command once per segment, with `--seat-swap-pairs --games 100` and each segment's base seed above; use distinct `M-505_s1` through `M-505_s4` experiment IDs and artifact paths. After all segments, run `mitsake/scripts/m505_analyze_seat_assignment.py` to create the aggregate JSON and report.
