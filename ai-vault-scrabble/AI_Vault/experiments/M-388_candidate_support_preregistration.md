# M-388 ? 12 versus 48 candidate support under paired sequential search

## Hypothesis

At the same 96 candidate-world evaluation budget, widening the existing `equity_score_union` move pool from 12 to 48 candidates and applying paired sequential elimination will lower independent holdout regret. The mechanism is candidate support: the allocator cannot select a useful move omitted before search begins.

This extends candidate-support research into bag-positive states with hidden opponent racks. M-367/M-368 tested full-legal root breadth in empty-bag exact endgames and found that increased coverage did not improve selection under those depth-limited procedures. M-388 instead holds the legacy depth-2 sampled-world evaluator fixed, varies the size of a heuristic pool, and allocates the same 96 calls to both.

## Cohort and information boundary

Use the 40 eligible public roots from the M-386 trace, in its frozen order. Read only the public trace and M-310 integrity audit; do not read M-386 panel outcomes or root-regret results. No opponent hidden rack, future draw, game score, or selector choice is an input. These reused positions are mechanism-development data, not independent confirmation. Keep roots with exactly 48 distinct legal wide-pool candidates and exact Python/Rust ordering parity; replace none. Require at least 30 completed roots.

## Arms and equal budget

Both arms use the `legacy` fixed-world transition and the same candidate-pool ranking function. Narrow is the first 12 moves from `equity_score_union` (top 12 equity plus top 12 score, merged and ranked). Wide is the first 48 moves from the same function with each rank cap set to 48.

- Narrow paired sequential: active counts `(12,6,3,2)`, rounds `(2,4,8,12)`, exactly 96 calls.
- Wide paired sequential: active counts `(48,24,12,6,3)`, rounds `(1,1,1,1,2)`, exactly 96 calls.
- Each stage shares each sampled opponent-rack world across all active candidates; stage streams are independently derived by root and arm.
- Holdout scores all 48 wide candidates on 256 new shared worlds. The same finite 48-candidate holdout oracle evaluates both selected actions.

Primary is wide minus narrow mean holdout simple regret, root-bootstrap 95% interval, 10,000 resamples, seed `3880001`. The mechanism signal requires mean contrast ? ?1 point and upper interval endpoint < 0. Each completed root must pass candidate legality/order, exact 96 calls per arm, 256 holdout worlds, finite-return, and stream-separation checks.

## Falsification, limits, and routing

The hypothesis fails its gate if mean improvement is above one point in magnitude or its interval includes zero. Fewer than 30 complete roots or any integrity failure makes the study inconclusive/invalid as specified. Per-root wall cap is 120 seconds; whole analysis cap is two hours; timed-out roots are never retried or replaced.

This is not a full legal-move oracle, and selected-move regret is conditional on the 48-move pool and depth-2 evaluator. A positive result requires fresh-position confirmation. It does not authorize a match claim or production change. M-380's online configuration remains stopped; champion/default/EX-182 remain unchanged. No game seeds are reserved or consumed.

## External-method note

This is fixed-budget best-arm identification, where candidate moves are arms and sampled rack/draw worlds are noisy payoffs. Sequential halving is an established baseline (Karnin, Koren & Somekh, NeurIPS 2013); M-388 tests whether its allocation remains effective when the support set expands under the same call budget. Published fixed-budget guarantees do not directly cover these paired, dependent returns.

## Freeze

Before any native evaluator calls, freeze the runner, focused tests, candidate generation/evaluator sources, NWL23, release extension, M-386 trace/M-310 audit hashes, and this protocol.
