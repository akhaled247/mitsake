# M1239 preregistration: M1099 Mitsake bingo opportunity and conversion

## Question and cohort

Does the early/mid bingo gap between M1099 wins and losses arise because Mitsake had fewer exact legal bingo opportunities, or because it failed to convert opportunities? Include every Mitsake (`search`) decision view in all 40 complete games (20 seat-swapped source-seed clusters), grouped by the frozen M1238 bag phases: early >45, mid 16–45, late 1–15, empty 0. Use only the acting player's recorded rack and public board. No outcome- or action-based exclusions.

## Measures

For each view, enumerate the exact legal move set and record whether a seven-tile bingo was available. Record whether the logged action was a legal bingo, and whether it was a play. Summarize per game and outcome by phase: legal bingo opportunities per decision, bingo plays per decision, conversion rate among opportunity decisions, and bingo plays per game. The primary descriptive quantities are early and mid opportunity rate and conditional conversion, wins minus losses. Use 20,000 paired-seed-cluster bootstrap replicates with fixed seed `12390001`; resample both seat-swapped games together. Keep denominator aggregation explicit; an undefined conversion rate is an integrity failure. This retrospective analysis is descriptive, not causal or a strength claim.

## Integrity and data handling

Freeze the M1099 trace/summary, preregistration, and local NWL23 lexicon hashes. Require exactly 40 games, 20 clusters, and complete Mitsake decision coverage. On every view, require native and Python exact legal move sets to agree; require each logged play to be present with matching score. Require all event rows to map to a summary game and each game to have all phases. Persist only numeric per-game/per-phase features and opaque hashes; never persist racks, boards, move identities, or unseen tiles. Stop without aggregate inference on any mismatch. No seeds are invoked or retired because this is a frozen-trace diagnostic.

## Amendment 01 — terminal score reconciliation

The first invocation stopped before aggregate output because one logged terminal play's `move_score` did not equal its placement-only legal move score. M1238 had already established that terminal `move_score` includes rack settlement. The unchanged legality gate is therefore: nonterminal logged score equals parsed placement score; on terminal plays, actor score delta equals logged `move_score`, which must be at least parsed placement score. Native/Python move-set parity and logged-action legality remain exact. No outcomes or bingo metrics were emitted by the stopped invocation; no cohort, measure, or bootstrap gate changes.

## Amendment 02 — absent per-game phase turns

The second invocation passed terminal reconciliation and stopped before aggregation because some individual games have no Mitsake decision in the empty-bag phase. The frozen trace can end immediately after the bag empties, so phase coverage is required across the full cohort, not separately within each game. Preserve zero decision/opportunity/bingo counts for an absent game-phase. Outcome contrasts use pooled counts (opportunity decisions / decisions; bingo plays / decisions; bingo plays / opportunity decisions) for each W/L group, and the same pooled ratios within each paired-cluster bootstrap sample. A zero denominator in a complete outcome or resample remains an integrity failure. No outcomes or bingo aggregates were emitted; measures and gates are otherwise unchanged.
