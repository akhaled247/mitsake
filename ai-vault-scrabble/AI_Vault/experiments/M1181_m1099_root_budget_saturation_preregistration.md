# M1181: M1099 public-position root-budget saturation screen

**Status: preregistered, seedless frozen-position diagnostic.** This tests whether Mitsake's current 6-root, 4-trial depth-1 action is sensitive to search sampling on ordinary early/midgame views. It is not a strength comparison, keep/revert court, or champion-adoption route.

## Frozen inputs and selection

Read only `M1099_turn_progress.jsonl`. Ignore game results, scores after the move, actual opponent actions, hidden racks, and all private game state. Retain search-seat rows with a valid public pre-move view and `event_type=completed_decision`. Group by the 20 distinct M1099 seed clusters. For each cluster, select the lexicographically earliest `(game_index, turn_index)` row with bag count `>45` (early) and the earliest row with bag count `16..45` (mid). Require exactly one view per cluster/phase; otherwise stop without substituting another cohort. This gives 40 public positions.

## Comparison

Use the current local Python/native engine on each frozen public view. Control is `SearchAgent(candidates=6, trials=4, rollout_depth=1, exact_endgame=True, exact_endgame_tile_threshold=6, reply_eval=max_score, rollout_utility=legacy, candidate_pool=equity, reject_score_sacrifice_override=True)`. Treatment changes only `trials=32`. Give each pair the same deterministic diagnostic seed, derived from cluster and phase, so the first four sampled worlds are nested. Do one unmeasured trie warmup before timing. No clock cap is applied; record full `choose()` wall for resource context, not as a fair-clock result.

## Measurements and decision

Primary diagnostic: treatment action differs from control, overall and separately for early and midgame, clustered by M1099 seed. Also record legal-action validation, completed/fallback work when exposed, and per-arm decision wall. Report the exact action strings and all 40 paired rows. No outcome-weighted analysis or post-hoc subset selection.

If 32 trials changes fewer than 20% of actions, close this budget hypothesis without a larger-trial follow-up on this cohort. If it changes at least 20%, this establishes only budget sensitivity; any value claim requires a distinct preregistration with fresh public positions and independent hidden-world evaluation. No matches, official seeds, source/default changes, or strength claims are allowed on M1181.

## Provenance

M1099 recorded 40 valid seat-swapped SIMMING games; its closeout reports a 19-0-21 champion record, with 19/21 losses first entering deficit in early play. This diagnostic uses the recorded public views only and does not treat that exploratory panel as an action-quality court. Runner: `mitsake/scripts/m1181_m1099_root_budget_saturation_diagnostic.py`.
