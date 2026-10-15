# Champion registry

Updated: 2026-10-14 session 29. EX-029 and EX-030 did not promote (D-029, D-030). EX-028 did not promote (D-028). Defaults are unchanged, so the champion behavior is still this row.

## Validated champion

| Field | Value |
| --- | --- |
| ID | `champion-legacy-depth1` |
| Behavior | `SearchAgent` defaults: `rollout_depth=1`, `rollout_utility=legacy`, `reply_eval=max_score`, `exact_endgame=True`, `pair_trial_samples=False`, `isolated_trial_sampling=False`, candidates 6, trials 4 |
| Git HEAD | `bdd88d6c4705e34c7812fda6f9daf55fc2f2c643` (`main`, ahead of `origin/main` by 2). Parent `7991c7a` is the previous registry value |
| Tree | Clean at `bdd88d6` before EX-027. After sessions 27 and 28 the tree is dirty: sampling tests, the EX-028 script and test, and vault notes. Defaults are unchanged. Do not treat the dirty files as a new champion. `agents.py` sha256 `196f8f0daa6d081674ace0c8753dabc1b75f54c2df781ec858b7bcabaefc709d`. Pre-EX-017 `agents.py` sha256 `ff577f1ed45c49d44d73b3bb4d8c58898ad6570cdd28c00c040afd56220c9d62` remains in `experiments/research_snapshot_EX-017_pre_impl_2026-10-13/` |
| Backend | Python default. Native max-score is opt-in (`SCRABBLE_NATIVE=1`, D-011) |
| Lexicon | ENABLE (`lexicons/enable1.txt`). Not CSW24 |
| Tests | Session 28: `python -m pytest --tb=line --override-ini addopts= -q` exit 0, 203 passed, 2 skipped, 94.23 s. `SCRABBLE_NATIVE=1` same command exit 0, 203 passed, 2 skipped, 89.29 s. Defaults unchanged |
| Strength | EX-013 control vs heuristic, 40 games, seed 20261010: W–D–L 17–0–23, mean spread **−30.95**. EX-019 control reproduced those spreads. Later opt-in experiments did not clear their adoption bars (D-016, D-017, D-018, D-019, D-022, D-023, D-027, D-028) |
| Last promotion | No promotion session 28. D-028 keeps this champion |
| Reproduce | `python -m scrabble_engine.match_eval --agent-a search --agent-b heuristic --games 40 --seed 20261010` with native unset or set explicitly. Do not pass `--search-rollout-depth 2` |
| Rollback | Defaults are already this champion. To drop the unused depth-2 code, restore `agents.py`, `search_stats.py`, `match_eval.py`, and `scripts/profile_search_three_positions.py` from `experiments/research_snapshot_EX-017_pre_impl_2026-10-13/`. Do not `git reset` or `git clean` |

## Best unpromoted candidate

`rollout_depth=2` with `generate_plays_best` (EX-018 mechanism, EX-019 match). Match invalid on wall time. Not champion. See `experiments/EX-019_depth2_strength_results.md`.

## Known limits of this champion

Search is behind the heuristic on ENABLE. One-ply legacy utility. Root move generation is Python. No challenge, clock, or CSW24. Details: `KNOWN_LIMITATIONS.md`.
