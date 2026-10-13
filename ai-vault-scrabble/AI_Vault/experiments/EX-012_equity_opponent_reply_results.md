# EX-012 results — equity opponent reply (session 10)

## Verified code path (pre-intervention)

- Root **candidate pool**: top `candidates` by `equity` (`agents.py`).
- Root **selection**: mean over trials of `move.score - max_opponent_score + leave` (not full `equity` on our move — exposure omitted in rollout).
- Opponent reply: `generate_plays_max_score` → greedy immediate score.
- Rack: `_sample_tiles(view.unseen, view.opponent_rack_size, rng)` — no hidden rack access.
- Exact endgame: unchanged; uses `PublicView` rebuild when bag empty and ≤6 tiles.

**Conclusion:** Objective mismatch **confirmed** (equity prefilter + greedy max-score reply + partial rollout utility).

## Intervention

`reply_eval="max_equity"`: opponent best play by `equity`; trial value `equity(our) - equity(reply)`.

## Matches (ENABLE, seed 20261010, 40 games, 6×4, exact endgame on, alternate start)

| Variant | W–D–L | Score-rate (95% CI) | Mean spread (95% CI) | Wall (s) |
| --- | --- | --- | --- | --- |
| Control (`max_score`) | 17–0–23 | 0.425 (0.27–0.58) | −30.95 (−61.4, −0.55) | 1613.5 |
| Treatment (`max_equity`) | 18–0–22 | 0.450 (0.29–0.61) | −20.80 (−54.0, +12.4) | 1496.6 |

**Paired spread change (treatment − control):** mean **+10.15** (SE 17.42, 95% CI −24.0 to +44.3).

## Preregistered decision

- Paired improvement ≥ +12: **not met** (+10.15).
- Win count ≥ 22: **not met** (18).
- Secondary vs greedy: **not run** (primary inconclusive; ~54 min additional wall time deferred).

**Outcome: inconclusive.** Default remains `reply_eval="max_score"`. Treatment available via `--search-reply-eval max_equity`.

## Commands

```text
python -m scrabble_engine.match_eval --agent-a search --agent-b heuristic --games 40 --seed 20261010 --search-reply-eval max_score --json-out AI_Vault/experiments/EX-012_search_vs_heuristic_control_2026-10-10.json
python -m scrabble_engine.match_eval --agent-a search --agent-b heuristic --games 40 --seed 20261010 --search-reply-eval max_equity --json-out AI_Vault/experiments/EX-012_search_vs_heuristic_treatment_2026-10-10.json
```

## Tests

Session end: **65 passed**, 1 skipped (Python); same with `SCRABBLE_NATIVE=1`.
