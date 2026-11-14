# M551 preregistration: repeated-seed posterior ensemble stability

**Date:** 2026-11-13. **Class:** opened-state Monte Carlo variance diagnostic; no independent confirmation or strength inference.

## Hypothesis

The mixed same-state LiftBits in M548/M550 reflect Monte Carlo variation in the RangeFinder posterior. Averaging true-leave posterior probabilities over five independently seeded, context-bound inference runs per state will yield a more stable estimate and positive ensemble LiftBits in at least 7/9 states.

## Frozen procedure

- Use all nine M548 states, fixed order, no exclusions/replacements. For each, run exactly five independent deterministic seeds, budget10, context-bound helper, 3s decision context, one thread, NWL23 and identical CGP/GCG. Exact parity preflight before every call. 20s per process, 600s combined cap, no retries.
- Record all run-level posterior probability, prior probability, LiftBits, simulation count, context and wall. For each state compute ensemble LiftBits as log2(mean posterior probability across five seeds / common prior probability). Also report run-level SD/range and sign changes. Compare ensemble LiftBits with the frozen M548 single-run value.

## Diagnostic gate

The ensemble hypothesis receives directional support only if ensemble LiftBits are positive in >=7/9 states and exceed the M548 single-run LiftBits in >=7/9 states. Otherwise reject this simple ensemble mechanism on this cohort. These opened states cannot establish generalization or playing strength; any adoption requires a new algorithm and held-out cohort. No production changes.
