# M504 preregistration: paired seat-swap diagnostic

## Question and hypothesis

M500 observed Mitsake mean spreads of +9.78 when it started and -25.24 when second, with 100 games per seat. Test whether this seat contrast replicates when both seat assignments share the same deterministic initial tile allocation.

Primary hypothesis: within each seed pair, Mitsake's spread is higher when it starts than when it plays second. This diagnostic estimates seat interaction, not general engine strength.

## Frozen design

- 100 fresh seed pairs, 20269078-20269177; 200 games total.
- For each seed, run `game_index=0` and `game_index=1`. `Game.new(seed)` fixes the same shuffled bag and initial seat-0/seat-1 racks; game index assigns Mitsake to opposite seats.
- Macondo v0.13.9 `FAST_ML_BOT`, NWL23, `macondo-tf`, CPU ONNX Runtime 1.29.1; Mitsake EX-182 settings exactly as M500.
- Same deterministic environment and helper seed contract as M500. Downstream states and Macondo calls may diverge after the opening, as expected.
- Collection cap 14,400 seconds; no retry, replacement, or seed substitution. Any illegal move, incomplete game, version mismatch, initial tile allocation mismatch, or timeout retires the full block.

## Analysis

Primary outcome is per-seed pair delta: Mitsake spread in the `game_index=0` game (Mitsake starts) minus its spread in the `game_index=1` game (Mitsake second). Report mean, SE, and two-sided 95% paired t interval (df=99). Seat asymmetry is supported for this cohort only if the interval lower endpoint is above zero; otherwise label inconclusive. Also report the pair-averaged spread and separate seat means with intervals. No pooling with M500 and no strength or promotion inference.

The source audit confirmed `Game.new(seed)` uses `random.Random(seed)`, shuffles the bag once, then deals seat 0 and seat 1 in fixed order; `play_search_vs_macondo` changes only the search seat from `game_index` parity. The paired runner records identical seed values and adjacent game indices, providing an auditable initial-deal match. Preserve each pair's output and seed mapping. Do not modify criteria after results are observed.

## Reproduction

From `mitsake/`, run `scripts/ex043_macondo_panel.py --experiment-id M-504 --base-seed 20269078 --games 200 --seat-swap-pairs --macondo-dir ../.tools/macondo-v0.13.9 --macondo-opponent macondo-fast-ml --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 12 --search-trials 8 --search-candidate-pool equity_score_union --search-reply-eval max_score --search-rollout-utility legacy --search-depth2-transition legacy --search-depth2-rack-sampling uniform --search-depth2-allocator uniform --search-depth2-objective spread --search-exact-endgame-tile-threshold 6 --turn-jsonl-out ../ai-vault-scrabble/AI_Vault/experiments/M-504_turns.jsonl --json-out ../ai-vault-scrabble/AI_Vault/experiments/M-504_results.json`. Use the frozen M500 environment including `SCRABBLE_ENGINE=rust`, pinned ONNX Runtime 1.29.1 via `MACONDO_ONNXRUNTIME_LIB`, `MACONDO_TRITON_MODEL_NAME=macondo-tf`, `MACONDO_BOT_SIM_THREADS=1`, `MACONDO_DATA_PATH=C:/GitHub/scrabble/.tools/macondo-v0.13.9/data`, `MACONDO_CGP_BOT_EXE=C:/GitHub/scrabble/.tools/macondo-cgp-bot-v0.13.9-cgo-1p2.exe`, and the same master seed/helper timeout. Verify the resolved helper path and its frozen SHA-256 before collection; verify the model is loaded from `MACONDO_DATA_PATH`; the default `macondo-cgp-bot.exe` is not acceptable. Set `GOMAXPROCS=1` only as an additional runtime cap; it does not replace the helper thread setting. The implementation freeze records exact hashes and command before collection.
