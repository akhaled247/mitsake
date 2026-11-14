# M570 preregistration: development audit of truncated equity reply support

**Date:** 2026-11-13. **Class:** exploratory model-compression diagnostic using M569 development traces; no confirmation or strength claim.

## Hypothesis

M565 supports a full-legal-move softmax over static equity at temperature 4 as a model of Macondo SIMMING_BOT choices. EX-215's stochastic top-K reply model was inconclusive and frequently hit the 1200ms depth-2 cap at K=4, tau=10. Before considering an updated reply model, measure how much probability mass and observed-action coverage the full T4 model assigns to its top K=4,8,16,32 equity replies on M569 traces. This is a computational support diagnostic only.

## Frozen data and method

- Use only the already-collected M569 Macondo v0.13.9 12-second trace (seeds 20269898-20269937), true rack telemetry recorded post-choice.
- Reconstruct each selected Macondo play uniquely from board delta and true rack; validate transition scores and tile/rack conservation. Exclude exchanges and terminal playout settlement rows from action choice scoring.
- For each legal play, compute Mitsake static equity from the true rack. Under the fixed all-legal softmax T4 distribution, record for K=4,8,16,32: cumulative probability mass of the top K plays; whether the actual Macondo play is in the top K; and conditional top-K log-likelihood when covered. Report game-equal descriptive summaries and uncovered count. No bootstrap, p-value, model selection threshold, or claim of policy equivalence.
- This reuses M569 only as development data. Any candidate selected here requires a new preregistered action-likelihood confirmation and separate equal-compute strength test on fresh seeds.

## Interpretation guard

High mass/coverage suggests the truncated support is plausible to investigate, but does not establish equal-cost execution or better search. Low coverage or mass rejects the top-K approximation as a faithful compression at that K. No source code or production default changes follow from M570.
