# EX-011 / HY-012 — SearchAgent exact endgame (session 9)

## Preregistration

`EX-011_search_exact_endgame_preregistration.md`

## Implementation

- `game_from_public_view` + `public_view_exact_eligible` when bag empty and ≤6 tiles on both racks (`EXACT_ENDGAME_TILE_THRESHOLD`).
- `SearchAgent(exact_endgame=True)` calls `solve_exact` instead of rollouts on eligible positions.
- `python -m scrabble_engine.match_eval` records per-game metrics (optional history).

## Session 9 strength baseline (pre-change, `play_series`)

| Matchup | W–D–L | Mean spread | Wall (20 games) |
| --- | ---: | ---: | ---: |
| search vs greedy | 10–2–8 | −2.5 | 69.6 s |
| search vs heuristic | 9–0–11 | −18.6 | 78.8 s |
| heuristic vs greedy | 13–1–6 | +17.8 | 50.0 s |

Seed 20261010, ENABLE, 6×4 search, alternate start.

**Finding:** two-ply `SearchAgent` is weaker than `HeuristicAgent` and not clearly stronger than `GreedyAgent` on this sample.

## EX-011 paired comparison (search vs greedy, same seed)

| Config | W–D–L | Score-rate | Mean spread | Total wall |
| --- | ---: | ---: | ---: | ---: |
| Control (`exact_endgame=False`) | 10–2–8 | 0.55 | −2.45 | (see JSON) |
| After (`exact_endgame=True`) | 11–1–8 | 0.575 | −0.30 | (see JSON) |

Artifacts: `EX-011_search_vs_greedy_control_2026-10-10.json`, `EX-011_search_vs_greedy_after_2026-10-10.json`.

## Verdict

- **HY-012 inconclusive:** score-rate improved +0.025 (0.55 → 0.575), below preregistered +0.10 bar. Wide CIs overlap.
- **Directionally positive** on spread (−2.45 → −0.30) with no control regression (control matches pre-change baseline).
- **Not evidence** that search beats heuristic or tournament-level play.

## Commands

```text
python -m scrabble_engine.match_eval --agent-a search --agent-b greedy --games 20 --seed 20261010 --json-out AI_Vault/experiments/EX-011_search_vs_greedy_after_2026-10-10.json
python -m scrabble_engine.match_eval --agent-a search --agent-b greedy --games 20 --seed 20261010 --no-exact-endgame --json-out AI_Vault/experiments/EX-011_search_vs_greedy_control_2026-10-10.json
```
