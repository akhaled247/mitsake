# Champion registry

Updated: 2026-10-13 session 26. A candidate is not a champion because it is newer. EX-026 did not promote. At session start the live commit was `7991c7a` (clean). This file had still said `5365d37` and a dirty tree. That parent commit is not the current HEAD. `7991c7a` ("101326 heuristic still champ") is the committed champion. EX-026 adds opt-in tracing on a dirty tree after that commit. Defaults are unchanged, so the champion behavior is still this row.

## Validated champion

| Field | Value |
| --- | --- |
| ID | `champion-legacy-depth1` |
| Behavior | `SearchAgent` defaults: `rollout_depth=1`, `rollout_utility=legacy`, `reply_eval=max_score`, `exact_endgame=True`, `pair_trial_samples=False`, `isolated_trial_sampling=False`, candidates 6, trials 4 |
| Git HEAD | `7991c7a63fd7e531996906b7773fa06526526c33` (`main`, ahead of `origin/main` by 1). Previous registry value `5365d37` was stale |
| Tree | Clean at `7991c7a` before EX-026. After EX-026 the tree is dirty: opt-in `decision_trace` only. Do not treat the dirty files as a new champion. Pre-EX-017 `agents.py` sha256 `ff577f1ed45c49d44d73b3bb4d8c58898ad6570cdd28c00c040afd56220c9d62` remains in `experiments/research_snapshot_EX-017_pre_impl_2026-10-13/` |
| Backend | Python default. Native max-score is opt-in (`SCRABBLE_NATIVE=1`, D-011) |
| Lexicon | ENABLE (`lexicons/enable1.txt`). Not CSW24 |
| Tests | Session 26: `python -m pytest -q --tb=line` exit 0, 190 collected, 188 passed, 2 skipped. `SCRABBLE_NATIVE=1` exit 0, 188 passed, 2 skipped in 85.95 s. Defaults unchanged |
| Strength | EX-013 control vs heuristic, 40 games, seed 20261010: W–D–L 17–0–23, mean spread **−30.95**. EX-019 control reproduced those spreads. Later opt-in experiments did not clear their adoption bars (D-016, D-017, D-018, D-019, D-022, D-023) |
| Last promotion | No promotion session 23. D-022 and D-023 keep this champion |
| Reproduce | `python -m scrabble_engine.match_eval --agent-a search --agent-b heuristic --games 40 --seed 20261010` with native unset or set explicitly. Do not pass `--search-rollout-depth 2` |
| Rollback | Defaults are already this champion. To drop the unused depth-2 code, restore `agents.py`, `search_stats.py`, `match_eval.py`, and `scripts/profile_search_three_positions.py` from `experiments/research_snapshot_EX-017_pre_impl_2026-10-13/`. Do not `git reset` or `git clean` |

## Best unpromoted candidate

`rollout_depth=2` with `generate_plays_best` (EX-018 mechanism, EX-019 match). Match invalid on wall time. Not champion. See `experiments/EX-019_depth2_strength_results.md`.

## Known limits of this champion

Search is behind the heuristic on ENABLE. One-ply legacy utility. Root move generation is Python. No challenge, clock, or CSW24. Details: `KNOWN_LIMITATIONS.md`.
