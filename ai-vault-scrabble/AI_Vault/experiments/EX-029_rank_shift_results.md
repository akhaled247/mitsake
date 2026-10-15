# EX-029 results — shared-rack rank order

Disposition: **RANK_SHIFT** (D-029). Mechanism study. No strength claim. No adoption.

Preregistration: `EX-029_rank_shift_preregistration.md`, saved before the replay.

## Measurement

Native replay of EX-021. Compared rows 117. Rollout decisions 109. Mismatches 0. Four-trial winner-notation checksum **60**, the EX-026 count. Equity rescore checks passed. Wall **250.81 s**, shared with EX-030 because one replay wrote both files.

Full rank order differed on **96/109** decisions (**0.881**). Mean Spearman correlation of the two six-candidate utility vectors: **0.432** on 109/109 decisions with variance in both vectors.

## Decision

**RANK_SHIFT.** The 0.20 bar is cleared. Defaults stay depth 1, `legacy`, `max_score`, six candidates, four trials, sampling flags false.

The order change says shared racks move more than the winning move. It does not say the shared-rack policy scores more points.
