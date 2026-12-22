# M1290: exact audit of recorded bag-empty actions

## Question

Do any recorded M1284 SearchAgent actions in bag-empty positions with 7-10 combined rack tiles lose an exact win/draw/loss category to an exact root action within the current bounded exact solver budget?

## Cohort

Use every M1284 control-arm public turn with `agent_id=search`, `move_kind=play`, `bag_count_before=0`, and 7-10 combined public rack tiles (`own rack length + opponent_rack_size`). The census found 50 views from 35 seed clusters. Sort by numeric cluster seed, game index, and turn index. Stop before exact calls if count, cluster count, or eligibility differs. Each unit is a public pre-move state; cluster is the resampling unit. Do not select or group by game outcome.

The bag is empty, so the full remaining rack multiset is exactly recoverable from the public board and own rack under the standard tile inventory. Reconstruct that state and require the tile invariant. Regenerate legal plays and require the recorded action to match exactly. No concealed rack field, draw sequence, or postgame result may be read.

## Procedure

For each frozen state, call native bounded exact score solving on the root state and on a copy after applying the actual recorded move. Each call has a 1,980 ms budget and `max_rack_tiles=10`; use fixed per-state solver seeds `129001121 ^ (cluster << 8) ^ view_index` for root and the same expression XOR `0x1290` for the continuation. Do not replace incomplete calls with static values. Record native/host time, nodes, action, exact spread, W/D/L category, legality, and completion.

A confirmed category miss requires both calls complete and the actual action's exact category below the root-optimal category. Report exact spread loss on paired states and censor all unpaired cases. Further solver engineering is justified only if there are at least 3 confirmed category misses and at least 8 paired complete states. This is a diagnostic continuation gate, not a production threshold or strength gate.

## Integrity and limits

Freeze source/lexicon hashes and full public-state cohort before solver calls; preserve durable per-position progress. Audit public reconstruction, action legality, exact call completion, tile invariants, and aggregate calculations. No games, Macondo calls, official seeds, or champion changes. The M1284 records are development evidence; no engine strength claim follows.
