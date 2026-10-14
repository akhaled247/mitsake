# Search-objective audit — 2026-10-12 (session 13)

The machine date is 2026-10-12. This file is the source-level account of what the engine computes. It is not a strength result and it does not change any default.

## 1. Audited revision and working tree

| Item | Observed |
| --- | --- |
| Branch | `master` |
| HEAD | `dc410acde4bfae295a8e3d25a2773bb8c4a2615b` (`101026 start local scrabble engine and record baselines`) |
| Tree | Dirty. Tracked edits and a large untracked tree were already present and were left in place. |
| This session | Added this report, `session_checkpoints/2026-10-12-session13.md`, `tests/test_search_objective_audit.py`, and short vault updates. No engine module was edited. |
| Native | `import scrabble_native` succeeds. Module file: user-site `scrabble_native\__init__.py`. |
| Processes | No `python.exe` from `Win32_Process` at inspection. `127.0.0.1:8765` is LISTENING, PID **16500** (the existing web server). It was not stopped. No `match_eval` job was running. |

`git status` at the start showed tracked modifications under `AI_Vault/` (state docs), `README.md`, `pyproject.toml`, `scrabble_engine/{agents,benchmark,board,cli,game,lexicon,moves,rules}.py`, and `tests/test_{game,scoring}.py`. Untracked work includes `scrabble_native/`, `scrabble_engine/{endgame,match_eval,native_bridge,move_gen_context,search_benchmark,search_stats,web_server,web_state}.py`, `web/`, `scripts/`, the later tests, and the experiment artifacts from EX-006 through EX-013. That matches the previously reported dirty `dc410ac` tree. It was not assumed; it was read from git.

`git_revision` in match JSON is `git rev-parse HEAD` (`match_eval.py` lines 19–32). It does not record the dirty tree. EX-013 already says this. It is still true.

## 2. Scope and files inspected

Vault: `README.md`, `CURRENT_STATE.md`, `NEXT_ACTIONS.md`, `SESSION_LOG.md`, `DECISION_LOG.md`, `EXPERIMENT_REGISTRY.md`, `HYPOTHESES.md`, `ARCHITECTURE.md`, `KNOWN_LIMITATIONS.md`, `BUG_LEDGER.md`, `session_checkpoints/2026-10-12-session12.md`, EX-013 preregistration and results, `RULES_COMPLIANCE_AUDIT_2026-10-11.md`, and the EX-013 JSON artifacts (recomputed, not rerun).

Code: `agents.py`, `evaluate.py`, `moves.py`, `rules.py` (score and bingo), `tiles.py` (faces, bingo constant, rack size), `board.py` (premium map), `game.py`, `endgame.py`, `match_eval.py`, `benchmark.py`, `native_bridge.py`, `cli.py` (which knobs are exposed). Tests listed in section 10. Rust `max_play_score` was not re-derived; parity is whatever the existing native tests lock.

No new match was launched. No external paper was required. The rules audit already cites WESPA Rules V5.1. This audit uses that for challenge, clock, and lexicon identity only.

### Historical claims checked against current code and artifacts

| Claim | Result |
| --- | --- |
| EX-013 missed its adoption bar | **Holds.** Recomputed from `games_detail`: paired mean **+2.125**, SE **3.7877**, normal 95% CI **−5.299 to +9.549**, **3/40** spreads changed. Control 17–0–23, treatment 18–0–22. Bar was paired mean ≥ +12 and wins + half-draws ≥ 22. The written results use −28.83 and −5.3 to +9.6; the JSON mean spread is **−28.825**. Rounding, not a different result. |
| `legacy` is still the default rollout | **Holds.** `SearchAgent.__init__` default `rollout_utility="legacy"` (`agents.py` 97). `make_agent("search")` does not override it (177–183). `match_eval` default is `legacy` (47, 190–193). D-013 was not edited. |
| B-002 was a shared native trie for in-memory lexicons | **Holds** as history. Current key is `id(lexicon)` (`native_bridge.py` 14–27). Regression: `test_native_trie_follows_each_lexicon_object`. |
| 120-turn guard marks truncation and does not finish the game | **Holds.** `TURN_GUARD = 120` (`game.py` 351–354). `play_match` sets `end_reason="turn_limit"` and does not settle racks (357–373). |
| Match output records backend, pairing, truncation | **Holds for current code** (`match_eval.py` 95–140): `movegen_backend`, `pairing_key` (the game seed), `agent_a_starts`, `truncated`, `scheduled_games`, `truncated_games`. **EX-013 files do not have these keys.** Those runs predate the fields. The results note that said the JSON does not record `SCRABBLE_NATIVE` is true of the artifacts and false of today's `match_eval`. Both statements stand if dated. All 40 EX-013 control games have `end_reason="playout"`. |
| Blank movegen tests use an independent oracle | **Holds.** `tests/test_blank_movegen.py` (window enumerator and hand scores). Not re-audited move by move. |
| Rules audit: no challenge, no clock | **Holds.** `RULES_COMPLIANCE_AUDIT_2026-10-11.md`. No `challenge` implementation was added. |
| ENABLE is not CSW24 | **Holds.** D-002. Development list remains ENABLE. The rules audit records that WESPA V5.1 Appendix 2 names Collins 2019, not CSW24. |

## 3. Decision pipeline

`SearchAgent.choose` (`agents.py` 111–164) is the only search decision. It never receives `Game.racks` for the opponent. It receives `PublicView` (`game.py` 88–108).

1. Clear the board-generation context cache.
2. If `exact_endgame` and `public_view_exact_eligible(view)`, rebuild a `Game` with `game_from_public_view` and return `solve_exact(...).move`. The solver's numeric value is discarded. On `ValueError` or `FuturesTimeoutError`, fall through. `solve_exact` as written does not start a timeout, so the timeout handler does not fire today.
3. Otherwise `generate_plays` for the acting rack. That list is every legal play the generator emits. Exchanges and passes are not in it.
4. If the list is empty, `_fallback_exchange` (223–234): exchange tiles whose `tile_leave` is below 0.5, or pass.
5. Sort the plays by `(equity, move.score, tie_key)` descending and keep `candidates` (default 6). Lines 132–136.
6. For each kept move, copy the board, place the tiles, and draw `trials` (default 4) opponent racks. Average `_rollout_trial_value`. Strict `>` updates the chosen move (157–159), so a tie keeps the earlier move, which is the higher root key.
7. Return that move. The mean is not added to equity. Equity only decided who entered the list, and who wins a tied mean.

`make_agent` and the CLI `best` / `analyze` / `selfplay` paths cannot select `max_equity` or `equity_minus_reply_score`. Only `match_eval` passes those flags (`match_eval.py` 149–168). CLI selfplay goes through `benchmark.play_series`, whose search defaults are `candidates=4`, `trials=3` (`benchmark.py` 76–77), not 6 and 4.

## 4. Equations

Notation below is the code's, not a renamed "equity" unless the term is the function `equity`.

`equity` (`evaluate.py` 95–99), only for `move.kind == "play"`:

```text
equity(board, rack, move) = move.score + leave_value(remaining_letters(rack, move.placements)) − exposure_penalty(board, move.placements)
```

A non-play returns `-1_000_000`. Root search never passes a non-play into this function.

`leave_value` (36–60) is a float. Start at the sum of `TILE_LEAVE`. Then, for each letter, subtract `1.5 * (count − 1)` when the letter is outside `{S, E, A, I, O, ?}` and `count > 1`. For `S` or `E` with `count > 2`, subtract `1.0 * (count − 2)`. Subtract 2.5 for at least two consonants and no vowels. Subtract 2.0 for at least two vowels and no consonants. Blanks are neither. Subtract 5 if `Q` is present without `U`. Add 1.5 if both are present. Empty leave is 0.

`exposure_penalty` (63–75) is `3.0 * (number of distinct empty TW squares orthogonally adjacent to a newly placed tile and not covered by this play)`.

`remaining_letters` (78–92) removes one rack tile per placement. A blank placement consumes a blank. The leftover blank is recorded as `"?"`, not as the letter it might have played.

### Root ranking

```text
key(move) = (equity(view.board, view.rack, move), move.score, tie_key(move))
```

Sort descending. Keep the first `candidates`. `tie_key` (102–110) is `(main_word, row, col, direction, placement tuples, exchange)`. Higher tuple wins. This is a total order, not a Scrabble preference.

`move.score` is the integer from `score_placements` at generation time (`moves.py` 297–321). The rollout does not rescore.

### `max_score` reply

`generate_plays_max_score` (`moves.py` 84–123). Same anchor walk as `generate_plays`. It keeps the max of `placement_score_total` and a deduped count. It does not return the move. If there is no play, `max_score` stays 0 and `count` stays 0 (96, and the running values start at 0).

With `SCRABBLE_NATIVE=1`, this function calls Rust `max_play_score` instead (`native_bridge.py` 58–68). `max_equity` does not.

Given a sampled rack, the selected quantity is that integer max. Ties among plays do not matter: only the number is kept.

### `max_equity` reply

```text
reply_value = 0                                      if generate_plays(after, sampled) is empty
            = max equity(after, sampled, reply)      otherwise
trial       = equity(view.board, view.rack, move) − reply_value
```

`agents.py` 197–210. `rollout_utility` is ignored (tested). The opponent objective is the same `equity` function, on the post-move board and the sampled rack. Pass and exchange are not candidates. If every play has negative equity, the least-negative play is still chosen. The empty-reply substitute is 0, not `-1_000_000`.

### `legacy` rollout (default on the max-score path)

```text
reply_score = generate_plays_max_score(after, sampled, lexicon).max_score
leave       = leave_value(remaining_letters(view.rack, move.placements))
trial       = move.score − reply_score + leave
choice      = argmax over the top-k candidates of the mean of `trials` trials
```

`agents.py` 211–220. Exposure is absent. Opponent leave and opponent exposure are absent. A second copy of leave is not added on top of `equity`, because `equity` is not in this expression.

### `equity_minus_reply_score`

```text
trial = equity(view.board, view.rack, move) − reply_score
      = move.score + leave − exposure − reply_score
```

`agents.py` 217–218. Leave and exposure appear once each. The subtracted term is the opponent's immediate score, not the opponent's equity.

### Exact endgame

Eligibility (`endgame.py` 27–41): game not over, bag empty, `len(rack_0) + len(rack_1) ≤ 6`. From a view: `bag_count == 0` and `len(view.rack) + opponent_rack_size ≤ 6`. The view predicate does not look at `over`.

```text
utility(state) = scores[root_player] − scores[1 − root_player]
```

after `Game.apply`, which adds the move score and, when a rack empties or six zeros land, the settlement in `game.py` 203–224. `wespa_double` adds `2 * opponent_face_total` to the player who went out. `transfer` moves that face total once. Six zeros subtract each rack's face total from its owner.

The search is alpha-beta over `_legal_actions` (113–115): `generate_plays`, or `[pass_move()]` if that list is empty. Exchanges are impossible with an empty bag. **A pass is not a legal solver action when any play exists.**

`SearchAgent` does not compare this utility with a rollout mean. If the solver returns, its move is the decision (`agents.py` 115–123).

### Final match result

For completed games, from the seat that agent A occupied (`match_eval.py` 86–98):

```text
score_a   = scores[0] if A started else scores[1]
score_b   = the other seat
spread_a  = score_a − score_b
outcome_a = 1 if score_a > score_b, 0.5 if equal, 0 otherwise
score_rate = mean(outcome_a) over completed games
mean_spread = mean(spread_a) over completed games
```

`summarize` (`benchmark.py` 29–65) uses the sample standard deviation with divisor `n − 1`, then `SE = sqrt(variance / n)`, then `mean ± 1.96 * SE`. `n < 2` yields null SE and null interval. `"games"` in that dict is the completed count. `scheduled_games` is the number requested. `truncated_games` is the difference.

`benchmark.play_series` drops `turn_limit` games before `summarize` and does not write per-game rows (90–106).

## 5. Term definitions

| Term | Where | Sign in the formula that uses it | Unit | Kind |
| --- | --- | --- | --- | --- |
| `move.score` | `rules._score_placements_inner`, stored on the `Move` | Added | Official points | Immediate. Premiums on new squares only. |
| Bingo | `rules.py` 217–218, `BINGO_BONUS = 50` when `len(played) == 7`, after multipliers | Inside `move.score` only | Official points | Immediate. Not a leave term. |
| `leave_value` | `evaluate.py` 36–60 | Added | Estimated points (hand table) | Static heuristic on tiles still on the rack. |
| `exposure_penalty` | `evaluate.py` 63–75 | Subtracted | Estimated points, 3 per opened TW | Static heuristic. |
| Opponent `max_score` | `generate_plays_max_score` | Subtracted in both max-score rollout modes | Official points | One sampled reply. Not a full opponent equity. |
| Opponent `equity` | `max_equity` branch only | Subtracted | Estimated points | One sampled reply, opponent's perspective, same function. |
| Playout bonus / six-zero deduction | `game.py` 203–224 | In exact utility and in real final scores | Official points | Terminal. Absent from every rollout mode. |
| Rack sample | `_sample_tiles` | Chooses the reply position | Tiles | Sampled. Mean over `trials`. |
| Exact `score_diff` | `endgame.py` 109–110 | The solver objective | Official final spread | Terminal tree. Not mixed into rollout means. |
| Match `spread_a` | `match_eval.py` 110 | Reported as A minus B | Official points | Realized game, after settlement if the game ended under the rules. |

Blank played: removed in `remaining_letters`, so its `TILE_LEAVE["?"]` of 18 is not kept. Blank kept: leave uses `"?"`. Face value of a blank on the board is 0 (`tiles.py` 33–36).

## 6. Objective-accounting matrix

| Quantity | Root rank | `legacy` | `equity − reply score` | `max_score` select | `max_equity` select | Exact endgame | Match result |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Root immediate score | Included | Included | Included | Excluded | Excluded | Included | Included |
| Root rack leave | Included | Included | Included | Excluded | Excluded | Excluded | Excluded |
| Root board exposure | Included | Excluded | Included | Excluded | Excluded | Excluded | Excluded |
| Opponent immediate score | Excluded | Included | Included | Included | Conditional | Conditional | Included |
| Opponent rack leave | Excluded | Excluded | Excluded | Excluded | Included | Excluded | Excluded |
| Opponent board exposure | Excluded | Excluded | Excluded | Excluded | Included | Excluded | Excluded |
| Future position value | Excluded | Excluded | Excluded | Excluded | Excluded | Included | Not applicable |
| Terminal penalties / transfers | Excluded | Excluded | Excluded | Excluded | Excluded | Conditional | Conditional |
| Bingo | Conditional | Conditional | Conditional | Conditional | Conditional | Conditional | Conditional |
| Sampling / uncertainty | Excluded | Included | Included | Excluded | Excluded | Excluded | Excluded |
| Exact-endgame value | Excluded | Excluded | Excluded | Not applicable | Not applicable | Conditional | Excluded |
| Final official score and spread | Excluded | Excluded | Excluded | Excluded | Excluded | Included | Conditional |

Notes for cells that are easy to misread:

- Root immediate score is inside `equity` and is also the second sort key (`agents.py` 134). In `equity − reply score` it is inside `equity` once, not added again.
- Root leave is in the prefilter and again in the legacy trial. The trial expression does not add `equity` to `leave`. See section 7.
- Root exposure changes who survives the top-k cut. Legacy trial value then ignores it. Locked by `test_root_rank_and_rollout_modes_select_different_moves`.
- Opponent immediate score in `max_equity` is only the score term inside opponent `equity`. A higher opponent score can lose to a higher opponent equity.
- Exact endgame includes opponent scores and our scores only along lines it can reach. Terminal settlement runs through `Game.apply` on those lines. Voluntary-pass lines are missing (B-003), so some six-zero settlements are unreachable. That is why those two cells are **If**.
- Bingo is +50 inside a 7-tile `move.score` (`rules.py` 217–218). It is not a separate weight. One-tile and two-tile moves have no bingo term.
- Sampling is the mean of `trials` draws inside each candidate (`agents.py` 144–156). Reply selection itself, given a rack, does not sample. Match SE is the SE of game results, not of racks, so the match cell is **Out** for this row.
- Exact value is used only on the exact path, and only the move is kept. It is not written into match JSON.
- Match final spread **In** the aggregate only when `end_reason != "turn_limit"`. Truncated rows still store `spread_a` (`match_eval.py` 95–98, 110). `test_mixed_truncation_drops_only_the_unfinished_game` locks a 20-point completed game against a truncated row whose raw spread is −8.

## 7. Classification

### Confirmed implementation defect

**B-003. Voluntary pass omitted.** `solve_exact`'s docstring says it returns the optimal score difference (`endgame.py` 124). `_legal_actions` (113–115) does not allow pass when a play exists. `Game.apply` does allow pass, and six scoreless turns settle both racks (`game.py` 186–187, 217–224).

Witness, built with `tests/test_endgame.py`'s tile-conserving helper, scores `[10, 5]`, `consecutive_zeros = 5`, board `CAT` on row 8 columns 7–9, racks `A Q` and `S`:

- Pass: six zeros. Deduct 11 and 1. Scores `[-1, 4]`. Spread **−5**.
- Every play leaves `Q`. `S` plays `CATS` for 6 and goes out. `wespa_double` adds 20. Best play spread **−18**. The solver returns that play and −18.

`test_pass_line_beats_every_play_when_the_sixth_zero_is_next` is the rules walk (passes). `test_exact_solver_selects_the_better_pass` expects the pass and is **xfailed** (strict).

This is not a privacy bug. The affected feature is the exact solver only, and only when a pass beats every play. The move it returns is still a legal play. Do not describe it as optimal, and do not run a new endgame-strength comparison until the action set includes pass. Leaving the default `exact_endgame=True` in place is deliberate: this audit does not change defaults.

Smallest fix: in `_legal_actions`, return the generated plays plus `pass_move()`. Do not add exchanges. Do not change `EXACT_ENDGAME_TILE_THRESHOLD`. The CATS hook in `test_exact_solver_picks_winning_hook` should remain, because going out is better than passing when the zero-count is 0. EX-011's published numbers stay as a record of the old action set.

### Documented design trade-off

- **Two-stage objective.** Root cut uses `equity` (score + leave − exposure). Default trial value is `score − reply + leave`. Exposure can drop a move before the trial, and the trial will not put it back. EX-013 tested replacing the trial with `equity − reply score` and did not meet +12 / 22 wins. D-013 keeps `legacy`. The hand fixture in the new test is score 20 with exposure 3 (equity 17) versus score 18 with exposure 0 (equity 18). With `candidates=2`, legacy picks 20 and `equity_minus_reply_score` picks 18. With `candidates=1`, both pick 18.
- **One opponent reply, no next draw.** Stated in `KNOWN_LIMITATIONS.md` and in the `SearchAgent` docstring (75–87).
- **Top-k after full generation.** Generation finishes, then the slice happens (`agents.py` 126–136). Default 6.
- **Reply policy never passes or exchanges if a play exists.** Same shape as `HeuristicAgent` and `GreedyAgent`.
- **Uniform subset of the unseen multiset**, not a model of past moves. HY-003 is still open and unimplemented.
- **Exact path only at ≤ 6 combined rack tiles and an empty bag.** Above that, with an empty bag, the one-ply path samples the entire unseen multiset, which is then the true rack. The objectives still differ.
- **Normal 1.96 interval**, not a t interval. Same formula the EX-013 write-up used.

### Potential modeling weakness

- **Going-out is invisible to one-ply.** `_rollout_trial_value` always subtracts a reply and never adds `2 * opponent face value`. `test_one_ply_legacy_omits_the_playout_bonus`: hook `T` onto center `A` scores **2** (the old DW is not reused), leave is empty, `Q` has no play in a lexicon of `AT`, legacy value is **2**. `Game.apply` ends `playout` and the score becomes **22**. The formula is doing what it says. The game rules award the other 20. The same gap exists for an opponent reply that would go out: only that reply's score is subtracted. This did not meet the bar for a defect against the written equation. It is the strongest strategic hypothesis in section 12.
- **`equity − reply score` mixes a heuristic and a raw score.** Deliberate EX-013 treatment. Inconclusive. Not evidence that the mix is stronger or weaker in general.
- **Samples are not paired across candidates.** Each candidate draws its own `trials` shuffles (`agents.py` 144–146). Earlier candidates advance `SearchAgent.rng`. The agent RNG is not reset per turn, so earlier moves in the game also change later draws. `test_samples_are_sequential_submultisets` locks call count and RNG-state change.
- **`max_equity` values a missing reply at 0** even though `equity` of a non-play is `-1_000_000`, and it will take a negative-equity play rather than pass.
- **Alpha-beta memo stores the value even after a cutoff** (`endgame.py` 152–167) with no bound flag. A cutoff at a minimizing node is an upper bound. Treating it as exact can in principle pick the wrong move. On the hook fixture, the pass-only fixture, and **40** random empty-bag positions within the tile cap, `solve_exact` matched an independent full minimax over the **same** action set (plays, or pass only if there is no play). No numerical witness. See unresolved questions.
- **`movegen_backend` is the environment variable**, not a trace of which function ran (`match_eval.py` 138). `max_equity` never calls the native generator. Old JSON has neither the field nor a dirty-tree id.

### No issue found within the inspected scope

- Leave is not added twice inside `legacy` or inside `equity − reply score`.
- Played tiles are not also left in `leave_value`.
- Bingo is not also added outside `move.score`.
- Root equity is not added to the rollout mean.
- Exact `score_diff` is not added to a rollout.
- Ordinary search does not take the opponent rack object. `public_view` puts opponent rack and bag into one `Counter` and exposes the opponent's count (`game.py` 92–101). `test_public_view_has_no_opponent_rack_field` checks the dataclass. The new sampling test checks that `_sample_tiles` is called with that counter and that size.
- When the bag is empty, unseen count equals `opponent_rack_size`, so the "sample" is the whole rack. That follows from conservation, not from reading the hidden list.
- `turn_limit` does not settle racks and stays out of `summarize`. A mix of one completed game and one truncated game keeps mean spread 20, not the average with the truncated row.
- Native trie identity is per lexicon object (B-002, fixed).
- EX-013 adoption arithmetic matches the files.

### Unresolved

- Whether the transposition-table cutoff pattern has a position, inside the tile cap, where `solve_exact` disagrees with full minimax on its own action set. The 40-position probe found none. A larger search was not run.
- Whether any EX-011 game would change if pass were added. That would be a new search of those positions. Not run. EX-011 is not being rewritten.
- Statistical uniformity of `random.shuffle` was not tested. The code is a shuffle of the multiset followed by a prefix (`agents.py` 237–249). This audit does not claim that prefix is a measured-uniform sample, and it does not claim the uniform-subset model is the right belief about a human rack.
- Full-board generator completeness against another engine. Existing tests compare small racks to an enumerator. This audit did not extend that.
- Native versus Python `max_score` outside the fixtures already in `test_native_max_score.py`, `test_blank_movegen.py`, and `test_max_score_generation.py`.
- No failed-game status exists. An exception in `play_match` aborts the series. There is no third bucket beside completed and `turn_limit`.

## 8. Hidden information and terminal states

Unseen tiles (`game.py` 92–96): one counter increment per opponent-rack tile and per bag tile. Own rack is excluded. Board tiles are excluded. Blanks use `"?"`. `opponent_rack_size` is `len(opponent rack)`. `bag_count` is separate, so the split is hidden while the bag is non-empty.

`_sample_tiles` expands the counter, shuffles with the agent's `random.Random`, and takes the first `size` items. Within one draw, copies cannot exceed the counter. If `size` exceeds the pool, the draw is the whole pool and no error is raised. `PublicView` from `Game` keeps `sum(unseen) = opponent_rack_size + bag_count`, so the shortfall does not happen on that path. A hand-built view can break it.

Draws are without replacement inside one sample. The next trial shuffles the full pool again. Candidates do not share a draw. Nothing rejects a sample that happens to equal the true rack.

Terminal path in the real game is `Game.apply` → `_finish_turn` → `_settle_playout` or `_settle_six_zeros`. The exact solver uses that same `apply` on clones. Rollouts do not. A root move that empties the rack is still charged a reply (section 7). The exact solver will not choose a pass that avoids a bad play (B-003). At 7 rack tiles the exact path is off even if the bag is empty; the one-ply path then sees the true combined rack as its only sample multiset, and still uses the one-ply equation.

`SearchAgent` on the exact path returns before any rollout, so a terminal spread is not counted twice. The later real `apply` of the chosen move scores that move once.

## 9. Match statistics and truncation

Spread sign: positive `spread_a` means agent A scored more than agent B, after mapping seats through `agent_a_starts`. Seat scores are also stored as `scores` (player 0, player 1). Those two arrays are not the same once B starts.

Win / draw / loss: outcomes 1, 0.5, 0. The `wins` field counts only 1.0. Draws are separate. Score-rate is the mean outcome, so a draw contributes one half there and zero to `wins`. EX-013 had no draws, so the published win counts match either reading. The preregistration's "wins + 0.5×draws" bar is the score-rate times `n`, not the `wins` field, whenever draws exist.

Pairing: game `i` uses seed `base + i`. A starts on even `i`. The other seat's search seed is `game_seed + 10000` (`match_eval.py` 57–78). `pairing_key` is the game seed alone. EX-013 control and treatment match on seed and `agent_a_starts` for all 40 indexes. Python control spreads match the fast control on all 40. This session's script recomputed that. It did not play games.

Truncation: `end_reason == "turn_limit"` sets `truncated`. Aggregates use the completed lists only. The detail row still has `outcome_a` and `spread_a` from the unsettled scores. A reader who averages `games_detail` without the flag will include unfinished games. `scheduled_games` and `games` differ in that case. EX-013 artifacts have neither `truncated` nor `scheduled_games`; every stored game ended `playout`.

JSON settings: current `play_series_recorded` writes the reply mode, rollout mode, candidate count, trial count, exact-endgame flag, endgame mode, lexicon name and size, and `movegen_backend` from `SCRABBLE_NATIVE==1`. CLI selfplay does not write the reply or rollout fields and uses the other candidate defaults. Those two commands are not the same experiment.

Hand check of `summarize`, locked in `test_summarize_standard_error_matches_hand_calculation`: outcomes `[1, 0, 0.5]`, spreads `[3, −3, 0]`. Mean outcome 0.5, outcome SE `sqrt(0.25 / 3)`, mean spread 0, spread SE `sqrt(3)`, intervals `mean ± 1.96 * SE`.

## 10. Tests

New file `tests/test_search_objective_audit.py`. Each test states a property the production helpers do not compute for themselves:

| Test | Claim | Oracle |
| --- | --- | --- |
| `test_rollout_equations_match_hand_arithmetic` | legacy `11 − 4 + 2.5 = 9.5`; equity mode `11 + 2.5 − 3 − 4 = 6.5` | `TILE_LEAVE["S"]`, `OPEN_TW_PENALTY`, stubbed reply 4 |
| `test_kept_blank_adds_its_leave_once` | kept blank adds 18 once; reply 0 | `TILE_LEAVE["?"]`; `Q` has no play in `{AT}` |
| `test_root_rank_and_rollout_modes_select_different_moves` | equity cut and legacy trial disagree; `candidates=1` hides the legacy winner | scores 20 vs 18, exposure 3 vs 0 |
| `test_samples_are_sequential_submultisets` | prefix respects counts; four draws for 2×2; arguments are the public unseen | counter bounds and RNG state |
| `test_one_ply_legacy_omits_the_playout_bonus` | legacy stays 2 when the rules pay 22 | face values 1+1 and `2 * 10` |
| `test_exact_eligibility_boundary` | 6 tiles eligible, 7 not; a non-empty bag is not | the predicate's inputs |
| `test_pass_line_beats_every_play_when_the_sixth_zero_is_next` | pass spread −5, best play −18 | `Game.apply` only |
| `test_exact_solver_selects_the_better_pass` | solver should pass | **xfail**, B-003 |
| `test_summarize_standard_error_matches_hand_calculation` | SE and 1.96 interval | the arithmetic in section 9 |
| `test_mixed_truncation_drops_only_the_unfinished_game` | completed spread 20; truncated row kept but excluded | stubbed `play_match` |

Existing rollout tests compare `_rollout_trial_value` to `equity` and `leave_value`. Those lock the wiring. They are not a second implementation. They were left as they are.

Commands (both exit 0 after the fixture fix noted below):

```text
python -m pytest -q --tb=line
$env:SCRABBLE_NATIVE='1'; python -m pytest -q --tb=line
```

**106 passed, 1 xfailed, 1 skipped**, 108 collected, each mode. The skip is `tests/test_web_api.py` around line 172: seed 3's rack has no blank, so that exchange case skips. It skipped in both modes. Native tests did not skip; the extension imports.

The first native run failed in `test_one_ply_legacy_omits_the_playout_bonus` because the fixture placed a rack blank (`letter='?'`) on the board and `native_bridge.pack_board_cells` rejects that (`native_bridge.py` 37–38). Legal play never does this. The fixture now designates dumped blanks as `E`. That is a test fix, not an engine change. Python and native were both rerun after it.

No production failure turned up in the suite. The xfail is the new detector, not a regression in old tests.

## 11. Performance, from the code only

Not measured in this session.

- Every ordinary decision pays one full Python `generate_plays` at the root, then `candidates * trials` reply generations.
- Default `max_score` replies can use the native walk. `max_equity` always materializes Python play lists, and it ignores `rollout_utility`.
- Samples are not reused, so the reply count is the product, not `trials` alone.
- Each sample shuffles the whole unseen pool.
- The exact path skips that product and instead clones the game through `to_dict` / `from_dict` at every node (`endgame.py` 83–89, 148–160), only while the combined rack is at most 6.
- `choose` clears the board-context cache on entry (113), so the cache does not survive across moves.

Prior wall-clock notes in EX-010 and EX-013 are historical measurements. This audit does not repeat them. EX-013's own write-up already says the fast arms were about 4.8 s/game and the Python control about 34.5 s/game, and that the JSON does not prove the native flag.

## 12. Roadmap

Rank: correctness first, then evidence, impact, reversibility, compute, and whether the item blocks something else. Nothing below is implemented here.

### Workstream A — correctness

**Next task: B-003.** Add pass to `_legal_actions`. Keep the rules-oracle test. Make the xfail test a normal passing test. Run `tests/test_endgame.py`, `tests/test_search_endgame.py`, and `tests/test_search_objective_audit.py`. No match.

| | |
| --- | --- |
| Evidence | Witness spreads −5 vs −18. Docstring says optimal. |
| Uncertainty | How often the missing pass changes a real game. Unknown until a later, separate count. |
| Risk | Move changes inside the six-tile window versus EX-011. Reversible by restoring the action list. |
| Compute | Tests only. |
| Blocks | Any new claim that exact endgame is optimal, and any new endgame-strength experiment. |

No other confirmed accounting defect outranks this. The one-ply playout gap is not in this workstream: the code matches its stated equation.

### Workstream B — search quality

Do not start these until B-003 is fixed or explicitly deferred. None is a default change without a preregistration. EX-013 is not to be rerun as-is.

1. **Credit a playout and skip the reply when the root move empties the rack and the bag cannot refill.** Mechanism: the one-ply number is 2 where the rules pay 22 on the audit fixture, because the bonus is 20 and the reply is 0. Evidence: `test_one_ply_legacy_omits_the_playout_bonus` and `game.py` 203–208. Uncertainty: how often a midgame bingo-out is in the top 6, and whether charging the reply currently hurts. Risk: changes the objective D-013 froze; can change more games than EX-013 did (that run changed 3/40). Compute: one paired match of the same shape as EX-013 (40 vs heuristic, seed 20261010) after the code change, plus the fixture test updated to the new equation. Do not treat a paper on expectimax as a reason to ship it.
2. **Pair the same sampled racks across the top-k candidates.** Mechanism: today each candidate gets a private shuffle sequence, so the comparison soaks extra noise. Evidence: the loop at `agents.py` 139–156. Uncertainty: with `trials=4`, noise may or may not change the argmax. EX-013's 37 identical games say the current objective often agrees with itself; pairing would not have created those three differences. Risk: low, but it changes chosen moves whenever the noise was decisive. Compute: determinism tests first; a match only if the hypothesis is about strength.
3. **Do not make "deeper rollouts" or "more trials" the next bet on this evidence.** EX-013 changed the trial formula and 37/40 games kept the same spread. The top-k is already equity-ordered. More depth is a new hypothesis with a higher compute cost and no new result that says the adoption bar was close. The paired interval was about −5 to +10, and the bar was +12.
4. **Leave table and exposure weights** stay frozen under D-007. HY-001 was inconclusive. Retuning on the same games is still rejected.
5. **`max_equity` as the opponent model** stays EX-012: inconclusive, +10.15, not adopted (D-012).
6. **Raising the exact-endgame cap** waits on B-003. A larger tree also multiplies the clone cost. No strength evidence in this audit for a new cap.

### Workstream C — evaluation methodology

Separate from strength.

- Record whether the tree is dirty, not only HEAD.
- Say in the JSON that `movegen_backend` is the process environment, and that it does not apply to `max_equity`.
- Keep using `truncated` when averaging `games_detail`. The aggregate already drops those rows. A helper that refuses a paired comparison with mismatched `(seed, agent_a_starts)` would match how EX-013 was checked by hand.
- CLI `selfplay` and `match_eval` do not use the same candidate defaults. Reports should name the command.

These do not block B-003. They also do not justify a new 40-game run by themselves.

## 13. What this audit does not establish

It does not establish that any rollout, reply mode, or endgame setting wins more games than another. EX-013 and EX-012 remain inconclusive on their own preregistrations. It does not establish that fixing B-003, adding the playout bonus, pairing samples, or searching deeper would raise score-rate. It does not re-estimate ENABLE strength and it says nothing about CSW24. It does not prove the generator complete on a full board. It does not prove the native and Python max-score walks agree off the existing fixtures.

The single next task is the B-003 action-set fix, with tests and without a match.

## Addendum — 2026-10-13 (session 15)

The findings above are the session-13 record. This addendum does not replace them.

**B-003 status.** Fixed in session 14. `_legal_actions` appends `pass_move()`. `test_exact_solver_selects_the_better_pass` has no `xfail`. The witness spreads in section 7 (−5 pass, −18 best play) are unchanged. Authoritative note: `BUG_LEDGER.md` row B-003.

**Transposition table, checked 2026-10-13.** `solve_exact` still stores `best` after `alpha >= beta` with no bound flag (`endgame.py`, `alphabeta`). A separate full minimax, which does not prune and does not read that table, matched the solver's root move and `score_diff` on:

- the CATS hook
- the B-003 pass witness
- the loose-cutoff position below
- 787 random empty-bag positions within the tile cap, seed 20261013, plus 292 further positions with up to 5 rack tiles, seed 7

On the loose-cutoff position (center `A`, racks `IB` / `OC`, scores 20–5, the small lexicon in `tests/test_endgame_oracle.py`), opponent replies after `AB` horizontal are `CAB` (true value 19) then `BO` (true value 5). Once a better root move has raised alpha to 32, the minimizer cuts off after `CAB` and the backed-up number is 19. The root still selects `BI` at 32, which matches the full minimax. One of those 787 positions reused a non-exact upper bound, and the reuse still had `cached <= alpha`. No root mismatch and no unsafe reuse (upper bound with `cached > alpha`, or lower bound with `cached < beta`) turned up. That is not a proof that every position inside the cap is exact.

**Key holes that did change a result.** The old key omitted `root_player` and the lexicon object. Reusing one `memo` across those differences returned the first search's value. Witnesses, before the key change: root player 1 after a player-0 search on the pass witness returned pass and −5; a fresh player-1 search returned play `AA` and 19. A CATS-only lexicon followed by a lexicon that also contains `AE`/`EA`, same memo, returned spread 8; a fresh search of the second lexicon returned 5. The key now includes `Lexicon.cache_token()` and `root_player`. `tests/test_endgame_oracle.py` locks both witnesses. `SearchAgent` does not pass a memo. `wespa_double` and `transfer` move the spread by the same amount (`game.py` `_settle_playout`), so the mode is not in the key.

Bound flags were not added. No single-search root error was shown, and a flag without a failing position would be an untested change to the solver.

## Addendum — 2026-10-13 (session 16)

Workstream B item 1 is now preregistered as EX-014 / HY-015 in `experiments/EX-014_root_playout_spread_preregistration.md`. The mode name is `root_playout_spread`. It was not implemented. No match was run. The section 7 and section 12 statements about the one-ply gap are unchanged. The fixture is still legacy 2 versus official difference 22, and that 20 is `2 * 10`.

## Addendum — 2026-10-13 (session 17)

`root_playout_spread` is implemented. On a root playout it returns `move.score + 2 * sum(tile.value)`, with no reply and no leave. Otherwise the max-score path is still the legacy expression. `max_equity` still ignores the flag. Exact endgame still returns before any rollout when the bag is empty and the racks sum to at most 6, so the audit fixture's `SearchAgent` choice is the solver's move. The match (exact endgame left on) paired mean was +0.10. Default remains `legacy`. Numbers: `experiments/EX-014_root_playout_spread_results.md`.
