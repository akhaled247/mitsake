# M-365: deeper shared-root endgame iterations — preregistration

## Objective and hypothesis

M-364's shared-root alpha-beta completed depth four on all 12 M-360 development positions, selected the same action as salvage on every position, and used 292 ms average wall time against 2,000–2,250 ms configured budgets. M-365 tests whether extending the same shared-root search beyond depth four can use some of that slack to improve exact move quality.

**H1:** Allowing shared-root iterative deepening through total root depth six, while retaining the last fully completed root iteration and using the same total position budget, reduces exact regret relative to M-364's depth-four result.

## Frozen treatment and reference

- **Reference:** M-364 root-depth-four selected action and exact regret, from the frozen raw artifact.
- **Treatment:** same legal top-eight-by-immediate-score plus observed candidate set, same candidate ordering, same alpha-beta and shared-TT implementation, same total budget `candidate_count × 250 ms`, same immediate-score fallback, but max root depth six.
- Every iteration must complete across the entire root candidate list before its selection can replace the prior completed choice. Partial deeper iterations are discarded.
- No root candidate, score objective, move ordering, tie rule, budget, or search bound may be changed.

## Data and outcomes

Use all 12 M-360 positions as development data only. These positions and outcomes have already been inspected in M-364 and cannot provide independent confirmation. Freeze the M-360 JSON SHA-256 `4ac3f2da0e9f27a18ffd93bc1167c8fac90d005a80f6ea3ee96fa0aa8c86e265`, M-352 trace SHA-256 `4b9aee48b27f631e9f9f839a754b5fdf3096ec47714d7a8a1233549d6962dc2f`, M-357 trace SHA-256 `007e5158d41034020cbb8c9341b80e0e6f226c46219c5d532e206aaee989085a`, and M-364 raw SHA-256 `c662863b951c25f142ffbc37ca0de04f15029423dc1078277db43d8305b1f3bc`.

Primary descriptive outcome: paired exact-regret difference, depth-six treatment minus depth-four reference. Report per-position completed depth, root nodes, actual wall time, configured budget, selected move, forced-action exact value, and timeout. Exact forced-action solves use the corrected child-to-move perspective and a 60-second cap; no substitutions. Use the same deterministic 10,000-resample game-cluster bootstrap procedure with RNG seed `3650001`, labeled development-only.

## Development continuation gate

Continue to a fresh independent position collection only if:

1. At least 8 positions have exact values for both choices.
2. At least 90% of positions complete a root iteration deeper than four.
3. Mean regret decreases by at least 2 points and the development game-cluster 95% interval upper endpoint is below zero.
4. Treatment p95 wall time is no more than 110% of the configured total budget, and every candidate identity is legal.

Failure rejects this depth-extension mutation on the current mechanism set; do not raise the depth or budget after observing results. Passing only justifies fresh independent position confirmation, not a strength claim or production routing.

## Correctness, limits, and promotion boundary

Reuse M-364's fixed-depth parity and timeout-fallback Rust fixture. Exact roots and selected-action monotonicity checks remain required. Wall cap is 2 hours. No new or held-out strength seeds are used. Do not change production defaults, the exact endgame threshold, champion, EX-182, or the formal promotion bar.

## Source continuity

This is a structural extension of the independently implemented candidate-limited root alpha-beta from M-364. It does not use B* confidence intervals or stochastic best-arm guarantees. See M-364's source transfer notes; no external source code is copied.
