# M1354 preregistration — separate support and capfill effects

## Question

M1350 compared a 12-wide equity/score union with the `equity4_score8_capfill` package. M1353 found that checkpoint selection changed 3/16 union roots and 0/16 capfill roots, while failing terminal value. Before pursuing any allocator or support modification, measure which factor changes decisions on fresh public states.

## 2×2 arms

Use four native SearchAgent configurations at 12 candidates, 8 base trials, depth 2, 1,200 ms depth-two cap, 2,000 ms total decision cap, 20 ms reserve, spread objective, legacy transition, uniform rack sampling, max-score replies, current score guard, flat clock policy and cooperative move generation:

1. `equity_score_union`, uniform allocator.
2. `equity_score_union_capfill`, capfill allocator.
3. `equity4_score8`, uniform allocator.
4. `equity4_score8_capfill`, capfill allocator.

This holds the root-support recipe constant for each allocator contrast, and the allocator constant for each support contrast. Use identical deterministic per-root RNG state, counterbalanced arm order, and the same public view. Record support size, action key, actual full/fallback calls, actual visits, elapsed wall time, cap hit and candidate IDs.

## Fresh outcome-blind roots

Use the first eligible player-0 public view from each of 16 fresh max-score self-play games, seeds 13540101–13540116, with at least 10 board tiles and bag count 20–45. Selection depends only on public state eligibility and seed order. Use no M1350/M1353 root or outcome field. If fewer than 16 roots can be produced, stop as infeasible.

## Diagnostic gate

The screen is mechanism-only. Report the four cell action choices and paired factorial contrasts by root. Advance a factor to a separately registered terminal-value experiment only if its paired contrast changes actions on at least 3/16 roots, all four arms finish each root within their common caps, and replaying the same root with the same RNG produces exact action/counter parity. No win/strength inference, external panel, default change, or post-result threshold change is permitted. No official match seeds are invoked.
