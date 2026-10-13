# EX-012 — Equity-aligned opponent reply in SearchAgent (session 10)

## Hypothesis (HY-013)

SearchAgent midgame rollouts rank root candidates by `equity` but evaluate trials with `our_score − max_opponent_immediate_score + leave`. Opponent replies use `generate_plays_max_score`. This objective mismatch makes search avoid strong equity plays and over-penalize lines where a greedy scorer could hit back.

**Claim:** Selecting the opponent reply by maximum `equity` (same static evaluator as `HeuristicAgent`) and scoring each trial as `equity(our_move) − equity(best_reply)` improves match strength vs `HeuristicAgent` without correctness regressions.

## Baseline (control)

- Git: dirty `master` at session 10 start (see session 10 checkpoint).
- `SearchAgent` with `reply_eval="max_score"` (current rollout).
- Parameters: `candidates=6`, `trials=4`, `exact_endgame=True`, seed base `20261010`.
- Lexicon: bundled ENABLE (`lexicons/ENABLE.txt`).
- Endgame: `wespa_double`.
- Rack sampling: `_sample_tiles(view.unseen, view.opponent_rack_size, rng)` — no opponent rack leakage.

## Treatment (single intervention)

- `reply_eval="max_equity"`: opponent best play = max `equity(after_board, sampled_rack, move)` over `generate_plays`; trial value = `equity(root) − best_reply_equity`.
- No changes to leave tables, `OPEN_TW_PENALTY`, exact-endgame threshold, native bridge, or UI.

## Protocol

| Match | Agent A | Agent B | Games | Notes |
| --- | --- | --- | --- | --- |
| Primary | search (control) | heuristic | 40 | seed 20261010, indices 0..39 |
| Primary | search (treatment) | heuristic | 40 | same seeds, same alternation |
| Secondary | search (control) | greedy | 40 | if wall-clock allows |
| Secondary | search (treatment) | greedy | 40 | paired spreads |

`match_eval` records per-game spreads, wall time, alternation. Compare paired Δspread (treatment − control) on identical `(seed, agent_a_starts)`.

## Success criteria

1. **Primary:** Paired mean spread improvement ≥ **+12.0** points (search as agent A vs heuristic) over 40 games, **and** treatment win count ≥ 22 (wins + 0.5×draws).
2. **Uncertainty:** If paired improvement is positive but &lt; 12, or win count 18–21, outcome is **inconclusive** — do not adopt as default.
3. **Regression:** Full pytest (Python and `SCRABBLE_NATIVE=1` if extension built); no new illegal moves in histories; secondary greedy match must not drop score-rate by more than **0.08** vs control on the same 40 seeds.

## Runtime budget

- Target ≤ 90 minutes for primary 80 games on ENABLE; report shortfall if fewer than 40 pairs complete.

## Decision rule

- **Adopt:** criteria (1) met and regressions clear → default `reply_eval="max_equity"`.
- **Reject:** paired spread worse or win count ≤ 17 → revert treatment code; keep artifacts.
- **Inconclusive:** retain `reply_eval` flag; default stays `max_score` until a follow-up experiment.

## Experiment ID

`EX-012` / `HY-013`
