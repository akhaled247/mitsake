# EX-013 — Equity-aligned rollout utility on max_score reply path (session 11)

## Hypothesis (HY-014)

SearchAgent ranks root candidates by `equity` but on the default (`reply_eval="max_score"`) path evaluates each trial as `move.score − max_opponent_immediate_score + leave_value`, omitting `exposure_penalty` on our move. That makes rollout selection favor lines that look good on score+leave but open dangerous TW squares, inconsistent with the equity prefilter and with `HeuristicAgent`.

**Claim:** Scoring each trial as `equity(our_move) − max_opponent_immediate_score` (same greedy reply policy and rack sampling) improves match strength vs `HeuristicAgent` without correctness regressions.

## Baseline (control)

- `reply_eval="max_score"` (unchanged).
- `rollout_utility="legacy"`: `move.score − reply_score + leave_value(remaining)`.
- Parameters: `candidates=6`, `trials=4`, `exact_endgame=True`, seed base `20261010`.
- Lexicon: bundled ENABLE (`lexicons/ENABLE.txt`).
- Endgame: `wespa_double`.
- Rack sampling: `_sample_tiles(view.unseen, view.opponent_rack_size, rng)` — no opponent rack leakage.

## Treatment (single intervention)

- `reply_eval="max_score"` (unchanged).
- `rollout_utility="equity_minus_reply_score"`: `equity(view.board, view.rack, move) − reply_max_score`.
- No changes to reply selection, search depth, trials, leave tables, `OPEN_TW_PENALTY`, exact-endgame threshold, native bridge, or UI.

## Protocol

| Match | Agent A | Agent B | Games | Notes |
| --- | --- | --- | --- | --- |
| Primary | search (control) | heuristic | 40 | seed 20261010, indices 0..39 |
| Primary | search (treatment) | heuristic | 40 | same seeds, same alternation |

`match_eval` records per-game spreads, wall time, alternation. Compare paired Δspread (treatment − control) on identical `(seed, agent_a_starts)`.

Score-rate: wins + 0.5×draws over games, agent A perspective.

## Success criteria

1. **Primary:** Paired mean spread improvement ≥ **+12.0** points (search as agent A vs heuristic) over 40 games, **and** treatment win count ≥ **22** (wins + 0.5×draws).
2. **Uncertainty:** If paired improvement is positive but &lt; 12, or win count 18–21, outcome is **inconclusive** — do not adopt as default.
3. **Regression:** Full pytest (Python and `SCRABBLE_NATIVE=1` if extension built); no new illegal moves in histories; treatment must not increase mean wall time per game by more than **15%** vs control on the same 40 seeds.

## Runtime budget

- Target ≤ **90 minutes** wall for primary 80 games on ENABLE; report shortfall if fewer than 40 pairs complete.

## Decision rule

- **Adopt:** criteria (1) met and regressions clear → default `rollout_utility="equity_minus_reply_score"`.
- **Reject:** paired spread worse or win count ≤ 17 → keep control default; retain treatment flag.
- **Inconclusive:** default stays `legacy` until a follow-up experiment.

## Experiment ID

`EX-013` / `HY-014`
