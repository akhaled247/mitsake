# Champion registry

Updated: 2026-10-16 session 39. EX-041 promoted (D-041).

## Validated champion

| Field | Value |
| --- | --- |
| ID | `champion-guarded-legacy-depth1` |
| Behavior | `SearchAgent` defaults: `rollout_depth=1`, `rollout_utility=legacy`, `reply_eval=max_score`, `reject_score_sacrifice_override=True`, `exact_endgame=True`, `pair_trial_samples=False`, `isolated_trial_sampling=False`, candidates 6, trials 4 |
| Git HEAD | `4ee5c1e54821204ae6d306fb7bbf45caa061940d` (`main`). Parent `bdd88d6` committed the session 27–29 notes. `agents.py` was not in that commit |
| Tree | Clean at `bdd88d6` before EX-027. After sessions 27 and 28 the tree is dirty: sampling tests, the EX-028 script and test, and vault notes. Defaults are unchanged. Do not treat the dirty files as a new champion. `agents.py` sha256 `196f8f0daa6d081674ace0c8753dabc1b75f54c2df781ec858b7bcabaefc709d`. Pre-EX-017 `agents.py` sha256 `ff577f1ed45c49d44d73b3bb4d8c58898ad6570cdd28c00c040afd56220c9d62` remains in `experiments/research_snapshot_EX-017_pre_impl_2026-10-13/` |
| Backend | **Rust default** (`SCRABBLE_ENGINE=rust`, D-R1-3). Native movegen on champion path. Opt-out: `SCRABBLE_ENGINE=python` |
| Lexicon | ENABLE (`lexicons/enable1.txt`). Not CSW24 |
| Tests | Session 28: `python -m pytest --tb=line --override-ini addopts= -q` exit 0, 203 passed, 2 skipped, 94.23 s. `SCRABBLE_NATIVE=1` same command exit 0, 203 passed, 2 skipped, 89.29 s. Defaults unchanged |
| Strength | P0 held-out panel `20261601`×40 vs heuristic: mean spread **+4.0** (EX-041 guard); paired Δ vs legacy champion **+53.25** (CI lower **+13.61**) |
| Last promotion | Session 39, D-041 |
| Reproduce | `python scripts/run_strength_panel.py --games 40 --base-seed 20261601` with `SCRABBLE_NATIVE=1` (guard is default). Legacy: `--no-search-reject-score-sacrifice-override` on `match_eval` |
| Rollback | Defaults are already this champion. To drop the unused depth-2 code, restore `agents.py`, `search_stats.py`, `match_eval.py`, and `scripts/profile_search_three_positions.py` from `experiments/research_snapshot_EX-017_pre_impl_2026-10-13/`. Do not `git reset` or `git clean` |

## Best unpromoted candidate

`rollout_depth=2` with `generate_plays_best` (EX-018 mechanism, EX-019 match). Match invalid on wall time. Not champion. See `experiments/EX-019_depth2_strength_results.md`.

## Known limits of this champion

Guarded search is **ahead** of heuristic on P0 held-out panel (+4.0 mean, 40 games); unpaired CI still wide. One-ply legacy utility. Root move generation is Python. No challenge, clock, or CSW24. Details: `KNOWN_LIMITATIONS.md`.
