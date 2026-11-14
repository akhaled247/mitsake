# M504 continuation record: complete untouched seed pairs

The first M504 process ended after terminal game indices 0-117. Structural inspection found 118 terminal games covering all 59 pairs from seeds 20269078-20269136, with no incomplete game and no duplicate execution. The experiment remains short of its frozen 100-pair sample; no scores or interim statistics were examined.

Continue only the 41 untouched registered pairs on seeds 20269137-20269177 (82 games), using the same frozen code, settings, helper, model, data path, and environment as M504. Do not replay any completed seed. Save the segment separately as `M-504_continuation_turns.jsonl` and `M-504_continuation_results.json`.

After all 200 games are present, combine the two telemetry segments in original seed/game-index order and apply the original M504 analysis unchanged: paired spread difference (index 0 minus index 1), paired t interval df=99, lower endpoint >0 gate, pair-averaged spread, and seat means. Any missing/duplicate game, invalid move, wrong version/configuration, or second process interruption retires the block without primary analysis. No pooling with other experiments.

Exact continuation command is the frozen M504 command with `--base-seed 20269137 --games 82`, the same `--seat-swap-pairs`, experiment ID M-504, and the two continuation output paths above. Environment remains explicitly bound to the pinned helper and v0.13.9 data path.
