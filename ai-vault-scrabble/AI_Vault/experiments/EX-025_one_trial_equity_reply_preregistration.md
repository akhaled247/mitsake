# EX-025 — Full equity reply, one trial

Written after EX-023. Full scope was not matched (prefix ×10 = 1687 s). Narrow scope missed the gate. This id tests the **full** equity reply with `trials=1` so each candidate gets one equity reply instead of four. Not a refit of the narrow match. Not EX-024.

## Policy

`equity_reply_flip=True`, `equity_reply_scope=all`, `trials=1`, candidates 6, depth 1, legacy, exact endgame on, floor off. Same flip rule: play the rollout argmax only if its value is strictly greater than equity rank 1.

## Runs

Native, search vs heuristic.

- Prefix: 4 games, seed **20261250**, both arms (flip off with trials 1, flip on with trials 1).
- If combined wall × 10 > **1200 s**, stop. No match.
- Match: 40 games, seed **20261260**, only if the prefix passes.

## Adoption

Same as EX-023: treatment mean `spread_a` ≥ **0** and 95% CI lower > **−8**, combined wall ≤ **1200 s**. Opt-in only. A miss stops further depth and further reply variants in this session.
