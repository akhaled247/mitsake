# EX-021 — Search vs heuristic disagreement audit

Preregistered before any EX-021 JSON. No strength match. No leave retune. No default change.

## Question

On positions from a short search-vs-heuristic match, how often does champion search (`rollout_depth=1`, `legacy`, `max_score`, exact endgame on, 6 candidates, 4 trials) play something other than the equity-best move, and how often is the heuristic move outside that top 6?

## Sample

- 4 games, seed base **20261120** (not 20261010, not 20261050).
- ENABLE, `wespa_double`, `SCRABBLE_NATIVE=1`.
- Seating matches `match_eval`: search is A, heuristic is B, A starts on even indexes.
- Playing search keeps one `SearchAgent` per seat for the game. Heuristic seats also get a one-shot `SearchAgent(seed=game_seed * 1000 + ply)` so every position has a search choice.
- Spread from these 4 games is not a result.

## Counts

Per decision with at least one legal play:

- `agree`: search notation equals heuristic notation.
- `override`: search notation differs from equity rank 1. Exact-endgame returns are counted separately and are not overrides.
- `outside_top6`: heuristic notation is not in the equity top 6.

`O` = overrides / rollout decisions. `C` = outside_top6 / decisions with a play. `A` = agree / decisions with a play.

## Branch (first match wins)

1. `O` ≥ **0.20** → next id is a one-ply policy: play the equity move unless the rollout lead over it exceeds a threshold. The threshold is not chosen in this file.
2. Else `C` ≥ **0.10** → next id raises the candidate cap, profile first.
3. Else `A` ≥ **0.85** → choices already match. No depth-2 match. Next id is a leave or reply hypothesis, not an implementation in this audit.
4. Else → if `O` ≥ `C` use branch 1, otherwise branch 2.

## Non-goals

40-game match. Depth-2 cap change. `TILE_LEAVE` edit. CSW. Commit.
