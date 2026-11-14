# M506 segment 3 interruption deviation

During segment 3 (`20269478-20269527`), the collection process and its session handle disappeared. A post-interruption process check found no live M506 runner. The segment turn file contains 81 started games: game indices 0-79 are terminal (40 complete paired seeds), and game index 80 is incomplete for seed 20269518. No score outcomes were inspected during recovery.

Disposition follows the preregistration: retire the affected seed pair 20269518, do not retry it or substitute another seed, and continue only untouched registered seeds 20269519-20269527 in a separate continuation artifact. Segment 3 therefore contributes 49 complete pairs, and the maximum full-cohort sample is 199 rather than 200 pairs. Any aggregate result must identify this attrition, use the mathematically appropriate df=198 interval for 199 observed pairs, and state that the exact preregistered 200-pair confirmation gate was not completed. The interruption does not change any settings or decision thresholds.

Partial artifact retained: `M-506_s3_turns.jsonl`. Continuation artifacts: `M-506_s3_cont1_turns.jsonl` and `M-506_s3_cont1_results.json`.
