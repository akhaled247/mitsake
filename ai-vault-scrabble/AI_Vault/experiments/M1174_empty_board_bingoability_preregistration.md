# M1174: separate rack-intrinsic and board-constrained bingo opportunity

Status: descriptive retrospective diagnostic; registered before computation. No strength or causal inference.

## Question

Does the M1126 loss/win gap in legal bingo availability remain when the same public actor racks are tested on an empty board, or is much of the gap caused by the current board's lane and cross-check constraints?

## Data and information boundary

Use all M1126 control and depth-2 Mitsake `decision_start` public views paired with their recorded `decision_complete` events. Use only each actor's public board and rack to compute bingoability. Outcomes are joined after all per-view legal-play counts are computed and are used only for retrospective descriptive grouping. No hidden rack, random world, new game, or match seed is used.

## Fixed measures

For each public position, count whether at least one legal move places all seven rack tiles on the actual board. On the identical rack, also test whether at least one all-seven-tile play exists on a fresh empty board under the local lexicon. Define `rack_intrinsic_bingoable` by the empty-board test and `board_suppressed` when the empty-board test is true but the actual-board test is false. Summarize position rates by arm and final game outcome; also report actual-board opportunity conditional on empty-board bingoability. Preserve one raw row per decision and the local lexicon hash.

Use the 40 M1126 seed clusters as the bootstrap unit for descriptive 95% percentile intervals on win-minus-loss differences in empty-board bingo rate, actual-board bingo rate, and board suppression among empty-board-bingoable positions. Resample the 40 clusters 10,000 times with seed 1174. Keep the outcomes retrospective and do not interpret intervals as causal effects.

## Limits

Empty-board bingoability measures rack potential under the opening-board center constraint, not future draws, playable board value, bingo score, or attainable win probability. The analysis can distinguish rack-intrinsic from current-board constraints descriptively; it cannot establish which mechanism caused a game loss. No implementation, match, seed, or champion decision is authorized.
