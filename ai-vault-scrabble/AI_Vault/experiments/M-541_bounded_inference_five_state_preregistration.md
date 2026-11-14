# M541 preregistration: five-state deadline-bound inference diagnostic

**Date:** 2026-11-13. **Class:** opened-trace mechanism screen; not independent confirmation or strength evidence.

## Hypothesis

The M540 parent-context fix bounds inference by the 3-second BestPlay context across varied rack/posterior sizes, instead of allowing the fixed leaf budget to overrun. Partial inference may retain positive true-leave information, but may be position-dependent.

## Frozen procedure

- Use exactly the five M539 fixtures and known true leaves (M530 seeds 20269678-20269682, game indices 0-4); no reselection and no new seed.
- Use only `.tools/macondo-cgp-bot-v0.13.9-context-bound.exe`, inference leaf budget 10, decision timeout 3 seconds, one thread, same fixed seed/lexicon/runtime as M539/M540. One treatment call per fixture; no retries. Exact parity preflight required before each call.
- Record inference elapsed, leaf simulations, posterior size/completeness, context status, process wall, selected move, and true-leave LiftBits against prior. Hard cap 20s/call, 120s combined.

## Gates and limits

Mechanism feasibility requires 5/5 exact parity and inference attempts, no process timeouts, and all process walls <=3.5s. Utility is descriptive: report number of positive LiftBits; do not promote or tune based on five opened states. Any failed gate is recorded without replacement calls. No production/default/champion/seed/promotion changes.
