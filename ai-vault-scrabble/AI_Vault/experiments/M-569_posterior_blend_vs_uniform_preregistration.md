# M569 preregistration: does the shrunk rack posterior beat uniform?

**Date:** 2026-11-13. **Class:** fresh held-out rack-composition diagnostic; no playing-strength comparison.

## Hypothesis and prior evidence

M568 independently confirmed that fixed half-shrinkage of the T4 choice posterior improves composition Brier over raw T4. Yet on both M566 and M568, the uniform reference had lower mean Brier than the posterior variants; M567 differed descriptively. M569 directly tests whether the fixed blend adds hidden-rack composition information over uniform on a new cohort.

## Frozen cohort

- Collect 40 fresh NWL23 games, seeds 20269898-20269937, against pinned Macondo v0.13.9 SIMMING_BOT at 12 seconds.
- Preserve EX-182 settings: Rust depth 2, 1200ms cap, 12 candidates, 8 trials, equity-score union, max-score reply, legacy utility; one thread, pinned helper/data/lexicon, post-choice Macondo-rack telemetry, and pinned opponent version.
- No replacements; stop at first Macondo panic or 3,600 seconds.
- Replay every complete game and verify board, scores, bag, rack sizes, terminal state, and hidden-rack isolation. Select the first eligible state per game using M566-M568 rules: at least five prior search plays; bag >=25; preceding Macondo turn is a play; preceding Mitsake action is a 1-6 tile play. Require at least 30 states. Compute no posterior metrics below that minimum.
- Read the true rack only as an offline label after predictions.

## Frozen comparison

At each selected state infer normalized T4 with 64 particles, 64-rack batches, and a deadline-aware 500ms cap. Treatment is the fixed composition blend `0.5*T4 + 0.5*uniform unseen composition`. Control is uniform unseen composition. Raw T4 is descriptive only. If inference does not update, use operational uniform fallback.

## Primary metric and gate

Primary paired difference: `Brier(blend) - Brier(uniform)`, lower is better. Use 20,000 game-bootstrap replicates with seed 569. Support added value from action history only if the 95% interval upper bound is below -0.00001. Falsify improvement if the lower bound is >=0; otherwise report inconclusive. No pooling with M566-M568, no tuning, no strength claim, and no production change.

This directly tests the posterior against its prior under the selected state distribution and inference budget. It does not establish strategic or competitive value.
