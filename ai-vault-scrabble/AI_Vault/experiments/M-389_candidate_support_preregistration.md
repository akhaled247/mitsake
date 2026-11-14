# M-389 ? compute-feasible 12 versus 48 candidate-support diagnostic

## Hypothesis and design

M-388's 48-candidate ? 256-world holdout exceeded its frozen 120-second root cap on the first root. M-389 retains the same hypothesis and 12-versus-48 `equity_score_union` pool, but reduces holdout to 64 shared worlds per root. Both arms retain exactly 96 paired sequential discovery calls per root. This is a substantive compute-feasibility correction, registered as a new experiment; M-388's protocol and partial run remain unchanged.

Narrow uses 12 candidates with schedule `(12,6,3,2)` and rounds `(2,4,8,12)`. Wide uses 48 with `(48,24,12,6,3)` and `(1,1,1,1,2)`. Each method shares a sampled rack world across all candidates active in a stage. Holdout evaluates all 48 candidates on the same 64 newly sampled worlds. Primary is wide minus narrow selected-action simple regret against the finite 48-candidate holdout oracle. Bootstrap roots 10,000 times with seed `3890001`. Signal requires mean ? ?1 point and 95% upper endpoint < 0.

## Cohort, integrity, and limits

Use the same 40 eligible public roots in frozen M-386 trace order and the M-310 integrity audit. Only public trace data are allowed; no panel, game results, hidden racks, or future draws. Keep exactly 48 unique legal wide candidates and exact Python/Rust ranking parity. No replacements. Require 30 complete roots, cap each root at 120 seconds and the analysis at two hours, and never retry a timeout. Any data-integrity, candidate-order, legality, budget, or finite-value violation invalidates the result.

The 64-world holdout has greater finite-oracle noise than M-386/M-387. M-389 is mechanism-only evidence on reused positions, conditional on the heuristic 48-candidate pool and legacy depth-2 evaluator. A positive signal requires fresh-position confirmation before any competitive screen. No seeds, production changes, champion changes, or EX-182 promotion.

M-367/M-368 examined broad root coverage in empty-bag exact endgames. This experiment tests a different regime: bag-positive public states, hidden-rack sampling, depth-2 values, and equal-budget candidate identification. Fixed-budget sequential halving is an established baseline; the experiment asks whether expanding move support improves simple regret when compute stays fixed.

## Freeze

Freeze the runner, tests, helper/evaluator sources, NWL23, release extension, exact M-386 trace and M-310 audit hashes, and this protocol before evaluator calls. M-388's partial outcomes are not inputs.
