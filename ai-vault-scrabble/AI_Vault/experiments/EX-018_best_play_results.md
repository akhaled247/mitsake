# EX-018 results — best-play generator (HY-019)

Decision: **D-020** (mechanism adopt). Profile gates **pass**. No strength match (out of scope for this id).

## Gates

| Gate | Result |
| --- | --- |
| Pytest Python | exit 0, 171 collected, 2 skipped |
| Pytest native | exit 0, 171 collected, 2 skipped |
| Best-play parity `(score, tie_key)` | pass (`tests/test_best_play.py` + existing blank fixtures) |
| Native Σ wall ratio ≤ 2.05 | **pass** (1.025) |
| Projected combined runtime ≤ 1200 s | **pass** (~1016 s point) |
| 40-game match | **not run** (EX-018 scope) |

## Implementation

- `generate_plays_best` / `BestPlayResult` in `moves.py` (Python walker + `SCRABBLE_NATIVE` bridge).
- Rust `best_play` / `generate_plays_best` in `scrabble_native` with `(score, tie_key)` parity.
- Depth-2 reply and counter in `agents._depth2_trial_value` call `generate_plays_best` instead of full `generate_plays`.
- `tie_key` moved to `moves.py` to avoid import cycles; re-exported from `evaluate`.

## HY-020

With native ratio **1.025**, reducing candidate count (HY-020) is **not** the next lever. Reassess only if a future profile regresses above 2.05 without a cheaper generator change. Do not retune leave values or change the depth-1 champion defaults.

## Next

Preregister a **new** experiment id if a depth-2 strength match is desired (gates now allow it on paper). Champion remains legacy depth-1 until such a trial adopts depth-2.
