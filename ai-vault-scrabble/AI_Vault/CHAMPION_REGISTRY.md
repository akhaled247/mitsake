# Champion registry

Updated: 2026-10-13 session 23. A candidate is not a champion because it is newer. EX-019 and EX-020 did not promote.

## Validated champion

| Field | Value |
| --- | --- |
| ID | `champion-legacy-depth1` |
| Behavior | `SearchAgent` defaults: `rollout_depth=1`, `rollout_utility=legacy`, `reply_eval=max_score`, `exact_endgame=True`, `pair_trial_samples=False`, `isolated_trial_sampling=False`, candidates 6, trials 4 |
| Git HEAD | `5365d37c90b3f7c6a443c2c637227797fca8c586` (`main`, tracks `origin/main`) |
| Tree | Dirty. Do not treat HEAD alone as the engine. Pre-EX-017 `agents.py` sha256 `ff577f1ed45c49d44d73b3bb4d8c58898ad6570cdd28c00c040afd56220c9d62` in `experiments/research_snapshot_EX-017_pre_impl_2026-10-13/` |
| Backend | Python default. Native max-score is opt-in (`SCRABBLE_NATIVE=1`, D-011) |
| Lexicon | ENABLE (`lexicons/enable1.txt`). Not CSW24 |
| Tests | Session 23: `python -m pytest -q --tb=line` exit 0, 171 collected, 2 skipped; same with `SCRABBLE_NATIVE=1` |
| Strength | EX-013 control vs heuristic, 40 games, seed 20261010: W–D–L 17–0–23, mean spread **−30.95**. EX-019 control reproduced those spreads. Later opt-in experiments did not clear their adoption bars (D-016, D-017, D-018, D-019, D-022, D-023) |
| Last promotion | No promotion session 23. D-022 and D-023 keep this champion |
| Reproduce | `python -m scrabble_engine.match_eval --agent-a search --agent-b heuristic --games 40 --seed 20261010` with native unset or set explicitly. Do not pass `--search-rollout-depth 2` |
| Rollback | Defaults are already this champion. To drop the unused depth-2 code, restore `agents.py`, `search_stats.py`, `match_eval.py`, and `scripts/profile_search_three_positions.py` from `experiments/research_snapshot_EX-017_pre_impl_2026-10-13/`. Do not `git reset` or `git clean` |

## Best unpromoted candidate

`rollout_depth=2` with `generate_plays_best` (EX-018 mechanism, EX-019 match). Match invalid on wall time. Not champion. See `experiments/EX-019_depth2_strength_results.md`.

## Known limits of this champion

Search is behind the heuristic on ENABLE. One-ply legacy utility. Root move generation is Python. No challenge, clock, or CSW24. Details: `KNOWN_LIMITATIONS.md`.
