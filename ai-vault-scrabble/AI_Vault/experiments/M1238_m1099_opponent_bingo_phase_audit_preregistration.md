# M1238 preregistration: M1099 early/mid opponent bingo audit

## Question and cohort

Were Macondo's visible bingo conversions more frequent in M1099 games Mitsake lost, particularly in the early and mid phases where losses accumulated deficits? Include all 40 complete M1099 games in the 20 paired seed clusters. Use every legal logged play by each actor. Phase cutoffs are frozen from M1099: early bag >45; mid bag 16–45; late bag 1–15; empty bag 0. No game, phase or move exclusions based on results.

## Measures

Parse each logged play against its frozen pre-move board and count placements; a seven-placement play is a bingo. For Macondo and Mitsake separately, record bingo counts and replayed raw placement points by phase. Primary descriptive contrasts are Macondo early and mid bingo counts/game, win minus loss; secondary contrasts are Mitsake bingos/game and overall phase placement-point totals. The M1099 `move_score` field includes endgame rack settlement on terminal turns: verify the actor's logged score delta equals `move_score`, and use parsed raw placement points for the phase metric. For nonterminal plays, require parsed raw score to equal `move_score`. Bootstrap 20,000 times over the 20 source-seed clusters, keeping both seat-swapped games together; fixed seed `12380001`. Report W/L means, differences, two-sided percentile 95% intervals and exact replay counts. The analysis is descriptive and cannot establish a causal policy effect or strength improvement.

## Integrity

Freeze M1099 turn trace and panel-summary hashes. Every recorded play must parse legally; nonterminal raw scores and terminal actor score deltas must reconcile as above. Each game must have complete phase coverage and map to the serialized result. Store opaque game/cluster hashes and numeric summaries only; do not persist boards, racks, move identities or unseen tiles. Stop without aggregate inference on any replay or game-count discrepancy.
