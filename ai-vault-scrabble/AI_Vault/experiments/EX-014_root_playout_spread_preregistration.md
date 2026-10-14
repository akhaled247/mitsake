# EX-014 — One-ply root playout spread (session 16)

Preregistered 2026-10-13. No treatment code, no default change, and no match has been run. HY-015 is not supported.

**No match evaluation is authorized until the preregistration exists, has been reviewed against the actual implementation, and the treatment passes its separate correctness tests.**

Intent, written before any outcome: I expect a later paired match, after those tests pass, to show search with `root_playout_spread` ahead of search with `legacy` by at least +10 mean spread points against `HeuristicAgent`, with the paired 95% interval's lower bound above 0. I would abandon adoption if that bar is missed, if the paired mean is negative, if the run is invalid, or if the correctness tests fail. The default stays `rollout_utility="legacy"`.

## A. Objective and hypothesis (HY-015)

### Modeling issue

On the default max-score path, `_rollout_trial_value` (`agents.py` 187–220) always scores

```text
legacy = move.score − reply_score + leave_value(remaining)
```

`Game.apply` does something else when the play empties the mover's rack and the bag cannot refill. `_play` draws replacements (`game.py` 155–160). `_finish_turn` then calls `_settle_playout` if that rack is still empty (`game.py` 184–185, 203–215). The one-ply number never adds that settlement, and it still subtracts a reply that the rules do not play.

This is the behavior the function documents (`agents.py` 82–84). It is not a second bug inside that equation. The question is whether replacing the equation on that one terminal branch improves match strength.

### Quantities, kept separate

| Quantity | Where it lives now | In the legacy number? | In the official score difference? |
| --- | --- | --- | --- |
| Immediate move score | `move.score` from `score_placements`. Premiums apply only to squares newly covered (`rules.py` 85–87, `_score_word` 279–296). Bingo of 50 is inside that score when seven tiles are played. | Yes | Yes, once |
| Rack leave value | `leave_value` (`evaluate.py` 36–39). Empty leave is 0. This is the placeholder table, not face value. | Yes | No |
| Exposure penalty | `exposure_penalty`, inside `equity` only (`evaluate.py` 63–75, 95–99) | No | No |
| Opponent reply score | `generate_plays_max_score(...).max_score` (`moves.py` 84–86) | Yes, subtracted | Only if the opponent actually moves |
| Reply leave, reply exposure, reply playout | Not computed on the max-score path | No | Only if that reply is played and ends the game |
| Going-out bonus | `_settle_playout` | No | Yes, when the rack stays empty |
| Final rack settlement | Same function. `wespa_double` adds `2V` to the player who went out. `transfer` adds `V` to that player and subtracts `V` from the opponent. `V` is `sum(tile.value)`. A blank's face value is 0 (`tiles.py` 33–36, 57–59). | No | Yes |
| Match score difference | `scores[mover] − scores[opponent]` after `apply` | The legacy number is not this difference | Yes |

`V` is face value. `TILE_LEAVE["Q"]` is −3 and `TILE_LEAVE["?"]` is 18. Neither is `V`.

### Why the treatment could help

With `exact_endgame=True`, `SearchAgent.choose` returns `solve_exact` before any rollout when the bag is empty and the two racks together hold at most 6 tiles (`agents.py` 115–123, `endgame.py` 27–41). That solver clones `Game` and calls `apply`, so it already settles a playout.

The rollout is what runs outside that window. The bag is empty and seven or more tiles remain on the two racks, or the bag still has tiles. A root play can end the game only in the first of those cases: every mover tile is used and `bag_count == 0`. The legacy value then charges a reply and omits `2V`. The official change in the mover's score difference is `move.score + 2V`. Ranking by the official change can prefer going out over a move the heuristic likes, or refuse a go-out whose reply charge was hiding a bad bonus. `HeuristicAgent` ranks by `equity` and has no playout term, so a match against it can show the difference when search's choice changes.

When the bag is empty, `unseen` is the opponent rack (`game.py` 92–102). The sample of `opponent_rack_size` tiles is that whole multiset. `V` is exact, not a Monte Carlo estimate. Trial count does not change it.

### Why it can fail or hurt

The branch is narrow. A bingo with tiles still in the bag does not go out: `_draw` refills and `_settle_playout` is not called. Most trials stay on the legacy expression. EX-013 changed every trial and still moved only 3 of 40 games.

Inside the window, the argmax compares an official terminal number with a heuristic number for every move that does not go out. A large `leave_value` can beat a modest bonus, and a large `2V` can beat a nonterminal line the heuristic overvalues. That mix can lose games.

`max_equity` ignores `rollout_utility` (`agents.py` 85–86, 197–210). This treatment does not change that path. Exact search does not call it. Opponent replies that would themselves go out are still scored as a bare reply score. Those are the interactions in section F.

### Null and alternative

**Null.** Against `HeuristicAgent`, on the paired design in section D, the mean of (treatment spread − control spread) is 0.

**Alternative, and the only adoption claim.** That paired mean is at least +10.0 and the pre-registered 95% interval has lower bound greater than 0.

A positive mean below +10, or a mean of +10 whose interval includes 0, does not reject the null for adoption purposes. It is inconclusive. The default does not move.

### Not this hypothesis

Do not add 20 to every rollout that uses the whole rack. Do not add the bingo again. Do not put `equity` or the exposure penalty into this mode. Do not rerun EX-013's `equity_minus_reply_score`. Do not treat the fixture below as a strength result.

## B. Fixed fixture

### What it is

Unit-test fixture only. Builder: `_going_out_game` in `tests/test_search_objective_audit.py` (213–247). Assertion: `test_one_ply_legacy_omits_the_playout_bonus` (250–272). There is no match-state JSON. The same position is not evidence about playing strength.

Session 16 reran that one test: `python -m pytest -q --tb=line tests/test_search_objective_audit.py::test_one_ply_legacy_omits_the_playout_bonus`. It passed. The numbers below are the assertions in that test plus the face values in `tiles.py`, not a new match.

### Setup

- Lexicon: `Lexicon(["AT"])`.
- `endgame_mode="wespa_double"`, seed 0, scores `[0, 0]`, `consecutive_zeros = 0`, turn = player 0.
- Bag constructed with `make_bag`, then emptied. Tile invariant asserted (100 tiles, 2 blanks).
- Center `(7, 7)` holds a real `A`. Player 0's rack is one real `T`. Player 1's rack is one real `Q`. Every other tile is on the board. Squares `(7, 6)`, `(7, 8)`, `(7, 9)`, `(6, 8)`, and `(8, 8)` are left empty so the hook exists. A rack blank dumped onto the board is stored as designated `E`, because a board blank must name a letter.
- The play under test places `T` on `(7, 8)`.

### Score arithmetic for this position

Row 7 of the premium map is `T..2...D...2..T` (`board.py` 17). Column 7 is the center `DW`. Column 8 is ordinary. `_score_word` applies a premium only when the square is in `new_squares`. The center `A` is already on the board, so its `DW` is not used. `A` and `T` are both face 1 (`tiles.py` 8–11). One new tile, so no bingo.

```text
immediate score = 1 + 1 = 2
leave_value([]) = 0
exposure is not in the legacy expression
Q has no play in {AT}, so reply_score = 0
legacy = 2 − 0 + 0 = 2
```

`Game.apply` of that move ends with `end_reason == "playout"`. `Q` has face 10. Adjustment amount is `2 * 10 = 20`. Player 0's score is `2 + 20 = 22`. Player 1's score stays 0. Official score difference is 22.

### Where the 20 points are

| Piece | Legacy | Official Δ(P0 − P1) | Share of the 20 |
| --- | --- | --- | --- |
| Immediate score | +2 | +2 | 0 |
| Leave | +0 | not scored | 0 |
| Exposure | omitted | not scored | 0 |
| Reply | −0 | no reply is played | 0 on this fixture |
| Going-out | omitted | +20 | 20 |
| Opponent score under `wespa_double` | not a separate term | unchanged | 0 |
| Total | 2 | 22 | 20 |

The gap is `2 * Tile("Q").value`. It is not a hidden premium, not the leave table, and not an exposure term. The reply happens to be 0 here, so this fixture cannot prove that a positive reply was skipped. Section 5 requires a later test where the reply score would have been positive.

`public_view_exact_eligible` is true here: bag 0 and `1 + 1 <= 6`. `SearchAgent.choose` with the default `exact_endgame=True` would return the solver move and would not call `_rollout_trial_value`. The fixture tests the one-ply function directly. It does not test a match decision.

## C. Control and treatment

Defined before any EX-014 match. The control string stays `legacy`. This document does not change the default in `SearchAgent`, `make_agent`, or `match_eval`.

### Control

`rollout_utility="legacy"` on `reply_eval="max_score"`:

```text
U = move.score − reply_score + leave_value(remaining_letters(rack, placements))
```

`make_agent("search")` already builds that default (`agents.py` 176–183). `match_eval` defaults `--search-rollout-utility` to `legacy` (`match_eval.py` 189–194).

### Terminal predicate

A trial is a **root playout** only when every line below is true.

1. `move.kind == "play"`. Pass does not empty the rack. Exchange needs 7 tiles in the bag (`EXCHANGE_MIN_BAG`), so it cannot arise at `bag_count == 0`.
2. `view.bag_count == 0`. If the bag has a tile, `_draw` puts at least one tile back and `_settle_playout` is not used.
3. `remaining_letters(view.rack, move.placements)` is empty. The mover's rack is the rack that emptied.
4. `sum(view.unseen.values()) == view.opponent_rack_size`. On a `Game.public_view` with an empty bag, unseen is exactly the opponent rack. A hand-built view that breaks this is not settled with a bonus.
5. `len(sampled) == view.opponent_rack_size`. The sample is the rollout's opponent rack. Under (4) that sample is the full unseen multiset, so the face sum does not depend on shuffle order.

Who went out: the player to move (`view.player`), and only that player. Whose tiles are valued: the sampled opponent tiles. The mover's leave is empty, so it contributes no face value.

### Treatment

Name: `rollout_utility="root_playout_spread"`.

On `reply_eval="max_score"`, if the trial is a root playout:

```text
V = sum(tile.value for tile in sampled)
U = move.score + 2 * V
```

Do not call `generate_plays_max_score` on that trial. Do not subtract `reply_score`. Do not add `leave_value`. Do not subtract `exposure_penalty`. Do not add the current `view.scores`. Do not add `BINGO_BONUS` outside `move.score`.

If the mode is `root_playout_spread` and the predicate is false, `U` is the legacy expression, including the reply subtraction and the leave term.

`reply_eval="max_equity"` keeps `equity(our) − equity(reply)` and ignores this mode, as it ignores `legacy` and `equity_minus_reply_score`.

### Why `2V` is once, in both endgame modes

Let `S` be the mover's score minus the opponent's score.

- `wespa_double`: mover gains `move.score + 2V`, opponent unchanged. `ΔS = move.score + 2V`.
- `transfer`: mover gains `move.score + V`, opponent loses `V`. `ΔS = move.score + 2V`.

The scalar `U` is `ΔS` for this move, not the absolute match score. Adding `2V` and also moving both rack scores would count the settlement twice. The match in section D uses only `wespa_double`. The correctness tests still check `transfer`, because the spread increment is the same only while `_settle_playout` stays as written (`game.py` 203–215).

### What the implementation must not change

The candidate loop in `SearchAgent.choose` (`agents.py` 139–160) still draws `_sample_tiles` once per trial before the value call. Skipping that draw would shift `SearchAgent.rng` and change later candidates' racks. Reply generation does not use that RNG. Skipping it on a root playout does not reshuffle anyone.

`solve_exact` is not modified. It already settles through `apply`.

`equity_minus_reply_score` is left as written. The new mode is a third value of the same argument, not a stack on the EX-013 mode.

### Opponent reply that goes out (excluded)

If the root move does not end the game, the opponent can still go out on the reply: they play every sampled tile, and the bag after the mover's draw is empty. Tiles drawn are `min(tiles placed, bag_count)`. Bag after the draw is `bag_count − tiles drawn`. The official continuation then changes `S` by

```text
move.score − reply.score − 2 * face(mover's leave)
```

Legacy uses `move.score − reply.score + leave_value(leave)` instead. `root_playout_spread` does **not** apply the reply-side correction. Folding it in later, because the match looked weak or strong, would be a second experiment.

Six scoreless turns (`_settle_six_zeros`, `game.py` 217–224) are also out of scope. The one-ply function does not model them today, and this mode does not start.

## D. Evaluation design

Do not run this section in the session that only writes this file. Do not run it until section 5 has passed and someone has checked that the implementation still matches section C.

### Matchup

| Arm | Agent A | Agent B | Games |
| --- | --- | --- | --- |
| Control | `search`, `rollout_utility=legacy` | `heuristic` | 40 |
| Treatment | `search`, `rollout_utility=root_playout_spread` | `heuristic` | 40 |

`HeuristicAgent` ranks by `equity` (score + leave − exposure) and never adds a playout bonus. Both search arms share the max-score reply, the same candidate cut, and the same exact endgame. The only planned difference is the scalar in section C. A win or a spread change has to come from decisions where that scalar changes the chosen move. Greedy would mix this with "search has a leave term." Heuristic already has leave and exposure.

`match_eval._make_side` passes `search_rollout_utility` only into `SearchAgent` (`match_eval.py` 149–169). The heuristic seat ignores it. This design does not use search versus search. That pairing would put the same mode on both seats and would not be EX-014.

### Shared settings

From current `play_series_recorded` defaults (`match_eval.py` 35–50, 172–194), except the treatment flag:

| Setting | Value | Source |
| --- | --- | --- |
| Lexicon | `lexicons/enable1.txt` via `default_lexicon_path` | `lexicon.py` 155–156. EX-013 recorded name `enable1`, 168,551 words |
| Endgame | `wespa_double` | `game.py` `ENDGAME_DOUBLE` |
| Candidates | 6 | `SearchAgent` default |
| Trials | 4 | `SearchAgent` default |
| Exact endgame | true | `exact_endgame=True` unless `--no-exact-endgame` |
| Reply | `max_score` | CLI default |
| Turn guard | 120 | `TURN_GUARD` (`game.py` 354) |
| Seed base | 20261010 | same pairing shape as EX-012 and EX-013 |
| Start seat | A starts when the game index is even | `match_eval.py` 57–59 |

Lexicon limit: ENABLE is the development list (D-002). It is not CSW24 and not the Collins file named in WESPA Appendix 2. No other local lexicon is configured. Results do not transfer to a tournament word list.

The seed base matches the old files on purpose, so the schedule is reproducible. It is **not** a license to reuse `EX-013_search_vs_heuristic_control_2026-10-11.json` as this control. That file predates the B-003 pass in `_legal_actions`. Both EX-014 arms are new runs on one tree, one after the implementation exists.

### Pairing

For index `i` in `0 .. 39`:

- `game_seed = 20261010 + i`
- `pairing_key = game_seed`
- `agent_a_starts = (i % 2 == 0)`
- the seat that is player 0 uses agent seed `game_seed`
- the seat that is player 1 uses agent seed `game_seed + 10000`

That is `play_series_recorded` (`match_eval.py` 57–79). Control and treatment must match on `seed` and `agent_a_starts` for every index. `Game.new` gets the same seed, so the opening deal matches until an agent chooses a different move.

The sample loop stays in the same order on both arms. RNG streams diverge only after a chosen move diverges. That is the utility change, not a second random stream.

### Truncation, errors, incomplete pairs

A pair is complete only if both JSON rows exist, `pairing_key` and `agent_a_starts` match, both `truncated` values are false, and both `end_reason` values are not `turn_limit`. Aggregates in `summarize` already drop truncated games (`match_eval.py` 95–98, 121). This experiment also drops the mate of a truncated game. Unsettled `spread_a` on a `turn_limit` row is not a result (D-014).

An exception in `play_match` aborts the series. There is no failed-game bucket. A partial file is not an arm.

If the number of complete pairs is not 40, the run is invalid. Repair and rerun both arms. Do not adopt from a prefix. Do not impute the missing spreads.

### Primary outcome

For each complete index, `Δ_i = spread_a(treatment) − spread_a(control)`, search as agent A after the seat mapping `match_eval` already stores.

- Primary estimate: mean of `Δ_i`.
- Sample variance uses the `n − 1` divisor, the same formula as `benchmark._standard_error` (`benchmark.py` 60–65).
- Standard error is `sqrt(variance / n)`.
- 95% interval is `mean ± 1.96 * SE`.

This is the normal interval EX-013 used. With many exact-zero deltas the normal shape is a rough description. It stays the pre-registered interval. A bootstrap or a sign test is not consulted afterward to change the decision.

Per-arm score-rate intervals from `summarize` are secondary. They are not paired.

### Secondary outcomes

Record, and do not use for adoption:

- wins, draws, losses, and score-rate for each arm (a draw is 0.5 in the rate and is not a win)
- count of indexes with `Δ_i ≠ 0`
- mean wall seconds per game, and the treatment/control ratio
- `movegen_backend`, lexicon name and size, `git_revision`, candidate count, trial count, exact-endgame flag, reply mode, rollout mode

`movegen_backend` is the `SCRABBLE_NATIVE` environment variable (`match_eval.py` 138), not a trace of which function ran. Both arms must record the same value. `max_score` may call the native walker; `max_equity` does not, and this match does not use `max_equity`.

### Runtime

EX-013 measured about 4.78 s/game and 4.85 s/game on the fast arms (191.1 s and 193.9 s for 40 games) and about 34.5 s/game on the Python control. Those are historical measurements on `legacy` and `equity_minus_reply_score`, not a promise for this branch.

At the fast rate, 80 games are about 6.4 minutes. At the Python rate, about 46 minutes. The budget is 90 minutes of wall time for the two arms together, carried from EX-013's budget because the match shape is the same 40 + 40. If 40 complete pairs are not finished by 90 minutes, the run is incomplete and invalid for adoption.

The terminal branch skips a reply generation, so a large slowdown is not expected from the formula itself. Adoption still requires treatment mean wall ≤ 1.15 times control mean wall on the same 40 seeds. EX-013's treatment was +1.5% against that same 15% cap.

### Commands (not authorized yet)

Future CLI, after `root_playout_spread` is an accepted choice and section 5 has passed. Refuse to overwrite an existing JSON (`match_eval.py` 204–206).

```text
python -m scrabble_engine.match_eval --agent-a search --agent-b heuristic --games 40 --seed 20261010 --endgame wespa_double --candidates 6 --trials 4 --search-reply-eval max_score --search-rollout-utility legacy --json-out AI_Vault/experiments/EX-014_search_vs_heuristic_control_2026-10-13.json

python -m scrabble_engine.match_eval --agent-a search --agent-b heuristic --games 40 --seed 20261010 --endgame wespa_double --candidates 6 --trials 4 --search-reply-eval max_score --search-rollout-utility root_playout_spread --json-out AI_Vault/experiments/EX-014_search_vs_heuristic_treatment_2026-10-13.json
```

Do not pass `--no-exact-endgame`. Do not pass `--overwrite` against EX-011, EX-012, or EX-013 files. Run both arms on the same working tree without editing `agents.py` between them. Record whether `SCRABBLE_NATIVE` was set.

## E. Adoption bar

Set before any EX-014 outcome.

### Why this is not the EX-013 bar copied forward

EX-013 required paired mean ≥ +12 **and** wins + 0.5×draws ≥ 22. That treatment rewrote every trial (`equity − reply score`). The win gate asks for a broad shift: the EX-013 control was 17 wins, so 22 wins is five extra wins in 40 games.

This mode is defined to return the legacy scalar except on a root playout outside the exact solver. A real correction can add a large spread in one or two endgames and leave the win count at 17, 18, or 19. A 22-win rule would then reject the effect the hypothesis is about. Win count stays secondary.

EX-012's paired mean was +10.15 with SE 17.4 (HY-013). That SE is the wrong noise model here. EX-012 changed the reply policy on ordinary positions, so many games moved. EX-013, which also changed the trial formula but left the reply policy alone, had paired mean +2.125, SE 3.79, 95% interval −5.30 to +9.55, and 37 of 40 deltas equal to 0 (`EX-013_rollout_equity_utility_results.md`). Same opponent, same 40-game pairing, same seed base. That interval is the noise cloud for a sparse utility change on this design.

### Bar

Adoption requires all of the following on one valid run:

1. 40 complete pairs.
2. Paired mean `Δ` ≥ **+10.0**.
3. The 95% interval's lower bound is **> 0**.
4. Treatment mean wall time ≤ 1.15 × control mean wall time.
5. Section 5 already passed, and the code that played the match still matches section C.
6. Both JSON files agree on lexicon, seed base, candidates, trials, exact endgame, reply mode, endgame mode, and `movegen_backend`.

+10.0 is the smallest integer threshold strictly above the EX-013 interval's upper end of +9.55. A result inside that cloud is not adopted. The interval requirement is separate: a mean of +10 with a wide SE, closer to EX-012's variance than to EX-013's, still does not adopt if 0 is inside the interval.

Missing the bar means the default remains `legacy`. Meeting the bar is sufficient to change the default to `root_playout_spread` in the results session. There is no extra judgment step after the numbers are known.

## F. Risks and limitations

**Double-counting settlement.** `move.score` does not include `_settle_playout`. The bonus is `2V` once, as `ΔS`. Implementing the treatment by adding `2V` on top of a value that already came from `apply`'s final scores would count it twice. The oracle in section 5 is `apply`'s score difference. The function under test must not call that same helper to produce its own return value.

**Terminal number versus heuristic number.** Only the root-playout branch changes. Other moves keep `score − reply + leave`. The comparison can favor the wrong move because those two units differ, even when the terminal branch itself matches the rules.

**`max_equity`.** The flag does nothing on that path. A match that switches reply mode and rollout mode together is not EX-014. EX-012 stays inconclusive and is not reopened here.

**Exact endgame.** At bag empty and at most 6 combined tiles, `choose` never asks the rollout. The fixture in section B is inside that window. Shipping the new mode cannot change that fixture's `SearchAgent` decision while `exact_endgame` stays true. The match keeps `exact_endgame=True` because that is the current agent. Disabling it would mix two changes. Positions the match can actually affect are empty-bag positions with 7 or more tiles on the racks, among the top 6 equity candidates, where one candidate uses the whole mover rack.

**Development lexicon.** ENABLE will call some going-out words legal that a tournament list would not, and it will miss others. The bonus is only as right as the move list.

**Variance and multiple comparisons.** One primary outcome. Secondary win counts cannot rescue a missed spread bar. The normal interval on a mostly-zero `Δ` is the pre-registered summary, and it is a blunt one. Forty games can miss a rare endgame gain. That is a reason the null survives, not a reason to lower +10 after the games are played.

**Overlap with earlier utility variants.** EX-013 subtracted a reply and swapped leave for exposure on every trial. This mode keeps that reply and that leave on every nonterminal trial, and on a root playout it drops both and adds `2V`. EX-012 replaced the reply model. Neither result is a prior for HY-015. D-013 still freezes the default at `legacy` until this bar is met.

**Excluded reply-side playout.** Section C states it and leaves it out. A negative or flat match does not authorize adding it under this id.

**Dirty tree.** HEAD at preregistration time is `dc410ac` on `master`, with a large uncommitted tree. `git_revision` alone will not identify the code. The results note has to name the tree the two arms shared.

## G. Decision rules

Applied in order. The first matching rule is the outcome. Do not relabel it after looking at secondary tables.

| Outcome | Condition | What happens to the default |
| --- | --- | --- |
| Invalid | Section 5 did not pass, or the implementation differs from section C, or the arms differ by anything other than the rollout flag, or pairing keys disagree, or `movegen_backend` disagrees, or an arm aborted, or complete pairs ≠ 40, or a historical JSON was overwritten | No adoption. Fix the run and rerun both arms. Do not quote the partial spreads as evidence. |
| Reject | The run is valid and the paired mean is **< 0** | Default stays `legacy`. |
| Adoption | The run is valid and every line in section E holds, including the wall-time cap | Default may become `root_playout_spread`. |
| Inconclusive | The run is valid, the paired mean is ≥ 0, and at least one adoption line fails | Default stays `legacy`. This includes a positive mean below +10, a mean ≥ +10 whose interval contains 0, and a strength bar that passed with a wall-time ratio above 1.15. |

A wall-time failure on an otherwise negative mean stays a rejection. The wall-time note is still recorded. It does not become a reason to prefer the treatment.

## 5. Required validation before any match

These are acceptance criteria for a later implementation session. This session does not implement them.

1. Independently compute the fixture's official consequences from `Game.apply` and from face values: immediate score 2, `V = 10`, adjustment 20, scores 22 and 0, difference 22. Legacy on that trial is 2.
2. Add a unit test for the treatment arithmetic only when the mode exists. The expected value is computed from `apply`'s before/after score difference, or from `move.score + 2 * face`, using `Tile.value`. The test must not call `root_playout_spread` to obtain the expected number.
3. Cover at least: a nonterminal move with tiles left in the bag; a nonterminal move with an empty bag and a nonempty leave; player 0 going out; player 1 going out; `wespa_double` and `transfer` (same `ΔS`); a blank on the opponent rack (`V` counts 0 for that tile); a case where the opponent has a legal positive-score play and the mover still goes out, so a wrongly subtracted reply would change `U`; a case where the predicate is false and `U` equals the legacy function on the same arguments.
4. The treatment's return value equals the `apply` score difference for those playouts. `apply` is the oracle. The utility function is not.
5. After the new branch exists, `rollout_utility="legacy"` on the section B fixture is still 2, and `Game.apply` is still 22. The control expression is unchanged.
6. With `exact_endgame=True` on the section B position, `SearchAgent.choose` does not call `_rollout_trial_value`. A monkeypatch that raises inside that function is the check. `solve_exact` still returns a move from `apply`'s tree, with no added bonus in the solver.

Until those hold, `match_eval` for EX-014 is not authorized.

## Experiment ID

`EX-014` / `HY-015`

## Addendum — 2026-10-13 (session 17)

Section 5 passed and the match in section D was run. Results: `EX-014_root_playout_spread_results.md`. Outcome under section G: inconclusive. Paired mean +0.10, 95% interval −0.096 to +0.296, 1 of 40 games changed, wall ratio 1.016. Default stays `legacy`. The paragraphs above that say the mode is unimplemented are the session-16 preregistration, not the session-17 tree.
