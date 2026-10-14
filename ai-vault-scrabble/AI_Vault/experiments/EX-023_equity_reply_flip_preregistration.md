# EX-023 — Equity reply flip

Preregistered before choice-changing code. Default search unchanged.

## Policy

Opt-in `equity_reply_flip`. Depth 1, `legacy`, exact endgame on, 6 candidates, 4 trials, floor off.

Trial value stays `move.score − reply_score + leave`. The reply is the opponent play maxing `(equity, score, tie_key)` on the sampled rack, or score 0 if none. Play the rollout argmax only when its mean is **strictly greater** than the mean of equity rank 1. Otherwise play equity rank 1.

Not EX-012 (that trial was `equity − equity`). Not a new lead floor.

`generate_plays_best` is score-only, so this reply uses `generate_plays`.

## Narrow fallback (pre-written)

If the full-scope prefix combined wall × 10 > **1200 s**, do not match on full scope. Switch to `equity_reply_scope=narrow`: max-score reply for every candidate, then replace the reply with the equity reply for equity rank 1 and for the max-score winner only. New prefix. If that also exceeds 1200 s, stop with no match.

## Seeds

Native, search vs heuristic, `wespa_double`, ENABLE.

- Full prefix: 4 games, seed **20261210**
- Full match: 40 games, seed **20261220**
- Narrow prefix: seed **20261211**
- Narrow match: seed **20261221**

## Adoption

Treatment mean `spread_a` ≥ **0** and 95% CI lower bound > **−8**. Combined wall ≤ **1200 s**. Pytest exit 0 both backends. Opt-in only. The +8 bar is reported, not required. A miss does not start EX-024.

## Non-goals

Second floor. Depth > 1. Leave retune. Closed seeds.
