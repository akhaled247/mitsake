---
title: Current state (ENABLE legacy)
audience: agent
agent_load: skip
---

# Current state

Updated: 2026-10-14 — session 34. EX-035 **INCONCLUSIVE** (D-035): frozen score filter on held-out seeds, mean **−0.112**, 95% CI **−0.444 to 0.118**, 232 positions, 10 games. Not adopted. Not a win rate. Defaults unchanged: depth 1, legacy, max_score, floor off, flip off, `decision_trace` off, `pair_trial_samples` false, `isolated_trial_sampling` false, candidates 6, trials 4.

Success level: **2, correct foundation**. Level 3 not met (SearchAgent still below HeuristicAgent on ENABLE).

## What runs

- `scrabble_engine` 0.1.0, Python 3.13.14, ENABLE lexicon.
- **Browser UI:** removed (R1-0b, D-R1-1). CLI + `match_eval` only.
- Search: default opponent reply = **max immediate score** (`reply_eval="max_score"`). Optional **`max_equity`** (EX-012 treatment, not default).
- Search rollout on max_score path: default **`legacy`** (`score − reply + leave`). Optional **`equity_minus_reply_score`** (EX-013, not default) and **`root_playout_spread`** (EX-014, not default).
- Optional **`rollout_depth=2`** (not default): `move.score − reply_score + counter_score + leave₂`, soft cap 2500 ms. Reply and counter use **`generate_plays_best`** (native when `SCRABBLE_NATIVE=1`). EX-018 profile ratio **1.025**. EX-019 match at that cap exceeded 1200 s combined. Champion default unchanged.
- **Optional native:** `SCRABBLE_NATIVE=1` for `generate_plays_max_score` and `generate_plays_best`. Equity reply still uses Python `generate_plays`. Root generation stays Python.

## Tests

Session 28: `python -m pytest --tb=line --override-ini addopts= -q` exited 0 (203 passed, 2 skipped, 94.23 s). `SCRABBLE_NATIVE=1` exited 0 (203 passed, 2 skipped, 89.29 s). Adds the EX-028 rank statistics (`tests/test_ex028_reply_calibration.py`). Opt-in decision traces remain in `tests/test_decision_trace.py`. Session 23 was 171 collected. Adds `generate_plays_best` parity (`tests/test_best_play.py`). Session 21 added opt-in depth-2 (`tests/test_depth2_rollout.py`). B-003's detector (`test_exact_solver_selects_the_better_pass`) is still in the suite. An independent minimax matches `solve_exact` on the hook, the pass witness, and the loose-cutoff endgame (`tests/test_endgame_oracle.py`).

Blank plays are compared to a window enumerator and to hand scores (`tests/test_blank_movegen.py`). Native max-score matches that Python summary on those fixtures. The native trie follows the `Lexicon` object (B-002).

`play_match` guard stays at 120 (D-014). `turn_limit` is excluded from match aggregates. `match_eval` records `movegen_backend` and will not overwrite an existing JSON file unless `--overwrite`.

## Rules compliance (2026-10-11)

Full audit: `AI_Vault/RULES_COMPLIANCE_AUDIT_2026-10-11.md`. Core WESPA mechanics (board, scoring, exchange, six zeros, `wespa_double` / `transfer`) traced and tested on **ENABLE**. **Not** CSW24-compliant; **not** tournament-ready (no challenge, clock, resignation). One regression test added: rejected plays leave state unchanged.

## Strength (EX-013, 40 games, seed 20261010, 6×4, max_score reply)

| Search vs Heuristic | W–D–L | Score-rate | Mean spread | Paired Δ (vs control) |
| --- | --- | --- | --- | --- |
| Control (`legacy` rollout) | 17–0–23 | 0.425 | −30.95 | — |
| Treatment (`equity_minus_reply_score`) | 18–0–22 | 0.450 | −28.83 | **+2.13** (95% CI −5.3 to +9.6) |

**Default unchanged** (`legacy` rollout). See `EX-013_rollout_equity_utility_results.md`. EX-012 (reply model) remains separate: inconclusive +10.15 paired Δ.

Session 9 reference (20 games): search vs heuristic 9–0–11.

## Search objective (session 13)

Full accounting: `SEARCH_OBJECTIVE_AUDIT_2026-10-12.md`. Defaults are still `reply_eval="max_score"` and `rollout_utility="legacy"`. Root order is `equity`, then `score`, then `tie_key`. Legacy trial value is `score − reply_score + leave` (exposure omitted). `equity_minus_reply_score` is `equity − reply_score`. `max_equity` ignores `rollout_utility` and uses `equity(our) − equity(reply)`. Those quantities are not added together. Exact endgame, when eligible, replaces the rollout and returns a move; it does not blend utilities.

**B-003 (fixed 2026-10-12):** `_legal_actions` appends `pass_move()` after the generated plays. On the witness (scores 10–5, five scoreless turns, racks `AQ` / `S`, `CAT` on the board) `solve_exact` returns a pass and spread −5. The six-tile cap is unchanged.

**Endgame table (session 15):** cutoff values are still stored with no bound flag (D-015). Full minimax matched the root on the checked positions, including one line that cuts off at 19 against a true value of 5. A shared `memo` used to ignore `root_player` and the lexicon; the key now includes both, via `cache_token()` for the lexicon. **B-004:** native trie and cross-mask caches no longer use `id()` or `(name, path)`. No strength match was run. EX-013 artifacts and conclusions are unchanged. The 2026-10-13 addendum is in `SEARCH_OBJECTIVE_AUDIT_2026-10-12.md`.

`root_playout_spread` scores a root go-out, when the bag is empty and the sample is the whole opponent rack, as `move.score + 2 * face value`, and it skips the reply. Every other trial stays on `legacy`. Exact endgame still replaces the rollout at ≤6 combined tiles, so the audit fixture (legacy 2, apply difference 22) is not a `SearchAgent` decision while exact endgame is on. EX-014 vs heuristic, 40 pairs, native: paired mean **+0.10**, 95% CI **−0.096 to +0.296**, 1 game changed. Inconclusive. D-016 keeps the default at `legacy`. See `experiments/EX-014_root_playout_spread_results.md`.

## Not done

Challenge mode (needs a 3.10.13 penalty choice). Clock, overtime, resignation. CSW file (not vendored). HY-016 depth-2 is opt-in; EX-018 cleared the three-fixture cost gate, EX-019’s 40-game match was **invalid** on wall time, and EX-020’s prefix does not authorize another 40-game run at cap 2500. Browser QA. Landing copy (session 35, 2026-10-16) names ENABLE and localhost and drops the post-game blunder review. Static page tests passed; a browser was not opened. Default-on native. Uncommitted web/analysis files remain in the tree. Champion record: `CHAMPION_REGISTRY.md`. Next hypotheses: `HYPOTHESIS_BACKLOG.md`.
