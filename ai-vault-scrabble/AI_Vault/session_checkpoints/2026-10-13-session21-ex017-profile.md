# Session checkpoint — 2026-10-13 session 21 EX-017 profile

## Delta vs session 20

- Implemented opt-in depth-2 (`rollout_depth`, `rollout_depth_ms_cap`) in `agents.py`, stats, `match_eval` flags, profile script overwrite guard.
- Tests `tests/test_depth2_rollout.py`.
- Profile four JSON files `profile_EX-017_depth{1,2}_*_2026-10-13_{python,native}.json`.
- Docs: profile, results, `CHAMPION_REGISTRY.md`, `HYPOTHESIS_BACKLOG.md`, `RESOURCE_BUDGET.md`, `RESEARCH_ROADMAP.md`. D-019.

## Git / source

- Branch `main`. HEAD `5365d37c90b3f7c6a443c2c637227797fca8c586`. Dirty before this session; still dirty. No commit. No reset.
- Pre-change snapshot `experiments/research_snapshot_EX-017_pre_impl_2026-10-13/`.
- Worktree isolation was not used: the validated engine is the dirty tree, and a HEAD worktree would drop it.

## Tests and profile

- `python -m pytest -q --tb=line` exit 0 (163 collected, 2 skipped).
- `SCRABBLE_NATIVE=1` same, exit 0.
- Native Σ wall treatment/control = 7.381/1.904 = **3.878 > 2.05**.
- Runtime point estimate **~2448 s > 1200 s** (sensitivity ~1726 s). Match not run.

## Decision

- D-019: do not adopt depth 2. Strength claim untested. Do not revise EX-017 thresholds.
- Champion remains legacy depth-1 (`CHAMPION_REGISTRY.md`).

## Next

EX-018 preregistered (`EX-018_best_play_preregistration.md`), not coded. Implement parity and a new profile next. No match unless that profile passes. Challenge penalty still needs a human.

## Resume

Read this file, `EX-017_depth2_bounded_rollout_results.md`, and `HYPOTHESIS_BACKLOG.md`. Do not launch the EX-017 40-game match.
