# Current state

Updated: 2026-10-13 — session 16 (EX-014 preregistration only). EX-013 remains closed; D-013 unchanged. No search default was changed. No match.

Success level: **2, correct foundation**. Level 3 not met (SearchAgent still below HeuristicAgent on ENABLE).

## What runs

- `scrabble_engine` 0.1.0, Python 3.13.14, ENABLE lexicon.
- **Browser UI:** `python -m scrabble_engine.web_server` → http://127.0.0.1:8765/
- Search: default opponent reply = **max immediate score** (`reply_eval="max_score"`). Optional **`max_equity`** (EX-012 treatment, not default).
- Search rollout on max_score path: default **`legacy`** (`score − reply + leave`). Optional **`equity_minus_reply_score`** (EX-013 treatment, not default).
- **Optional native:** `SCRABBLE_NATIVE=1` for `generate_plays_max_score` only (equity reply path uses full `generate_plays` in Python).

## Tests

`python -m pytest`: **112 passed**, **1 skipped**. With `SCRABBLE_NATIVE=1`: same, after the cache-token fix. The skip is the web exchange case when the seed-3 rack has no blank. B-003's detector (`test_exact_solver_selects_the_better_pass`) passes. An independent minimax matches `solve_exact` on the hook, the pass witness, and the loose-cutoff endgame (`tests/test_endgame_oracle.py`).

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

One-ply rollouts still charge an opponent reply and omit the playout bonus when the root rack is emptied. That matches the written one-ply formulas. It is not a second bug inside those formulas. EX-014 / HY-015 preregisters a separate mode, `root_playout_spread`, for that gap. The mode is not implemented. The hypothesis is not supported. The audit fixture (legacy 2, `Game.apply` difference 22) is a unit-test check of the accounting, not a strength result. See `experiments/EX-014_root_playout_spread_preregistration.md`.

## Not done

Challenge mode (needs a 3.10.13 penalty choice). Clock, overtime, resignation. CSW file (not vendored). Search still below heuristic on ENABLE. HY-012 retest at n≥40. Full `equity` rollout still not default. Browser QA. Default-on native.
