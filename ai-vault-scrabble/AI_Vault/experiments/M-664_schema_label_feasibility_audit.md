# M664 source and schema feasibility audit

**Date:** 2026-11-15  
**Status:** PASS, source/schema only; no M658 game rows or terminal labels inspected.  
**Primary family:** Evaluation / learned value models (M664 streak 1).  
**Question:** Can the M658 HASTY_BOT self-play logs support actor-relative terminal W/D/L labels grouped by game without exposing hidden information to state features?

## Evidence examined

- M658 frozen config assigns HASTY_BOT to both player slots; pilot report records 10,000 games and 229,165 turns and explicitly says outcomes were not read.
- Only CSV headers were read from the two M658 logs. Turn columns are `playerID,gameID,turn,rack,play,score,totalscore,tilesplayed,leave,equity,tilesremaining,oppscore`; summary columns are `gameID,HastyBot_score,HastyBot1_score,HastyBot_bingos,HastyBot1_bingos,HastyBot_turns,HastyBot1_turns,first`.
- Pinned Macondo source `automatic/automatic_utils.go` shows turn/game identity is nickname-based: summary scores are `PointsForNick("p1")` and `PointsForNick("p2")`; summary headers are generated in the same configured player order (`playerNames(players)`). Logged turn `playerID` uses those `p1`/`p2` nicknames. The final `first` field is not needed to map an actor to its score.
- Existing M657 replay code reconstructs each root before its logged move, uses only public board/current actor rack/public tile accounting/scores/bag count/ply/scoreless count for features, replays the recorded move and checks score/inventory, then emits actor-relative W/D/L from the two final summary scores. Its feature schema contains no terminal score or outcome field.
- M659's factorized model returns three logits per state/action and has already passed synthetic complete-legal-action CPU feasibility; it has not been trained.

## Finding and limits

The available fields and source semantics are sufficient to construct actor-relative terminal W/D/L labels and game-grouped examples. This is structural feasibility only. No M658 rows, game summaries, score values, frequencies, or outcome labels were read. Exact replay, one-to-one turn/game coverage, seat-to-summary mapping, legal move/rack consistency, and terminal-score reconciliation remain mandatory fail-closed gates after the M664 protocol and builder are frozen.

The labels describe the realized HASTY_BOT-vs-HASTY_BOT trajectory. They do **not** identify counterfactual outcomes for unplayed legal actions. Any complete-action scoring treatment is therefore a selected-action outcome predictor, not a causal Q-value estimator; only a separately preregistered direct competitive match can establish strength.

## Decision

Proceed to preregister a selected-action W/D/L prediction experiment using M658 as training only, fresh game-grouped validation and sealed test cohorts, and the existing factorized state/action representation. Do not resume, rewrite, or use M660's data allocation. No seeds or M658 outcome values were accessed during this audit.

## Reproduction

Source-only commands: inspect `mitsake/scripts/m657_dataset.py`, `mitsake/scrabble_engine/factorized_value.py`, `mitsake/scripts/m658_autoplay_feasibility.py`, and the pinned Macondo source references above. Header-only read used Python `csv.reader` to read exactly the first record of each M658 CSV; no data-row iteration occurred.

## Pre-access terminal-score correction (2026-11-16)

A deeper source audit after the initial feasibility decision found that `PlayBestTurn` writes `totalscore` and `oppscore` after `Game.PlayMove`; a terminal play can therefore include end-rack settlement. The initial M657-style actor-only replay check was not sufficient proof of both final totals. Before any M658 row or outcome access, M664 was amended to reconstruct the post-turn score pair, check both nonterminal transitions, reconcile both final scores and both per-player turn counts to the summary, and fingerprint the native runtime. See `M-664_terminal_score_replay_amendment.md`. This is a prospective correction, not an observed M658 data anomaly; if replay rejects a block, the protocol retires it without weakening checks.
