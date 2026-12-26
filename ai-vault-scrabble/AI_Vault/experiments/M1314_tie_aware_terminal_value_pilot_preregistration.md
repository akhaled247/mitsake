# M1314 tie-aware paired terminal-value pilot

**Status:** bounded local counterfactual development pilot. No Macondo match panel, champion change, external strength claim, or reuse of M1297 data. **Date:** 2026-12-22.

## Question

Does a fresh, action-changing public-root comparison provide enough direct terminal match-point variation to justify a small regularized model that retains tied/zero outcomes? This pilot measures information content only; it does not fit, tune or select a policy.

## Roots and paired worlds

First run a separate one-root end-to-end smoke using seeds `13114991-13114993` (first eligible seed only); it must collect a legal root, complete all four terminal traces, and replay each trace. Smoke data are excluded from the main pilot. Then collect one first eligible player-zero public root from each fresh self-play seed `13114001-13114008`. The source game uses current SearchAgent self-play; admit bag 20-45 and at least ten board tiles, without filtering on eventual outcome. Compare the actual native champion root action with static native equity rank one. Preserve roots where the actions are identical; they contribute exact zero action effect and remain in the unconditional aggregate.

For every root, draw four independently seeded complete hidden rack/bag assignments from that root's public unseen multiset. Under each assignment and each fixed continuation (`max_score`, `depth1_search`), run both root actions to terminal on the same world. Preserve the raw paired match-point difference (static minus champion) in `{-1,0,+1}` and spread difference for every world/policy pair. Replay every terminal action trace. Root seed is the statistical cluster; worlds and continuation policies are repeated measures, not independent roots.

## Predeclared feasibility rule

Retain every zero and tied outcome. Report unconditional zero/negative/positive counts, per-root means by continuation, cross-policy sign agreement including zeros, spread, bootstrap uncertainty over the eight root clusters, and total simulation time. Advance only to a new-data model-feasibility preregistration if at least 10% of the 64 paired world/policy differences are nonzero and at least three of eight roots have a nonzero mean under at least one continuation. Do not use this pilot to train or validate a model. If this bounded pilot has less variation, stop this route. M1297 data, including exposed held-out summaries, stay quarantined.
