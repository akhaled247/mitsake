# M1267: bag-empty exact-score decision screen

Date: 2026-12-21

## Question

On real M1126 bag-empty positions beyond the current six-tile exact dispatch,
does the current 6x4 action lose exact win/draw/loss category to the bounded
native exact-score solver when each solver call receives a 1,980 ms budget?

## Frozen cohort and procedure

- Freeze every M1126 control public play state with an empty bag and 7-10
  combined rack tiles. The seedless census found 40 states from 34 clusters;
  stop if the frozen count differs.
- For each state, run the current native depth-1 SearchAgent with six equity
  roots, four trials, exact dispatch threshold six, and a 2,000 ms total
  decision deadline with 20 ms reserve.
- Solve the same state with `native_solve_exact_bounded(max_rack_tiles=10)`
  using a 1,980 ms native budget. Apply the current SearchAgent move to an
  independent reconstructed state, then solve that continuation with the same
  1,980 ms budget. Keep incomplete searches censored; do not substitute static
  values or infer their result.
- Count a confirmed W/D/L miss only when both exact calls complete and the
  current move's exact continuation category is below the exact root category.
  Report spread delta, node counts, native-reported time and host-call wall.

## Interpretation

This is an exact endgame diagnostic on 40 archived development states, not a
competitive strength comparison. A potential follow-up is warranted only if
at least three confirmed W/D/L misses appear and the root and continuation
solves each complete on at least eight states within their 1,980 ms native
budgets. No threshold or source change follows automatically. This differs
from recent 250 ms outcome-only screens by using full exact score and the
current production decision limit; it must also report censoring.

No game outcome, opponent panel result, or match seed is used. Selection and
exact-solver seeds are frozen as 126701021/126701121, with bootstrap seed
126701221 if descriptive uncertainty is reported.
