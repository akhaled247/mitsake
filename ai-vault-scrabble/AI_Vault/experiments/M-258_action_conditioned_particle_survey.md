# M-257 survey: action-conditioned rack-particle proposals

## Why the EX-243 implementation needs a different proposal

EX-243's ordinary prior particles rarely contain all tiles of a newly observed opponent play. Its fallback rule then resets the filter, so the deployed behavior loses nearly all cross-turn history. Raising the particle count or changing the fallback cutoff would repeat the same rejection mechanism and would not solve the support problem.

Sequential Monte Carlo provides a direct mechanism for this case: guide the proposal using the new observation, then correct particle weights by the target-to-proposal probability ratio. Doucet, Godsill, and Andrieu (2000), [*On Sequential Monte Carlo Sampling Methods for Bayesian Filtering*](https://doi.org/10.1109/78.857623), describe proposal distributions and importance correction as the general way to incorporate observations while propagating particles. Gilks and Berzuini (2001), [*Following a Moving Target—Monte Carlo Inference for Dynamic Bayesian Models*](https://doi.org/10.1111/1467-9868.00280), motivate moving-target updates and rejuvenation. For this Scrabble state, a guided proposal can sample racks from the legally constrained support that contains the observed played multiset, avoiding the near-zero support of unconditional rack draws.

## Proposed transfer

For every update, condition the proposal on (a) tiles the agent is known to have drawn and (b) the observed opponent play's tile multiset, including blank identities. Preserve the existing EX-222 move-choice likelihood and temperature. For each ancestor particle, compute the proposal probability and the corresponding target transition probability, including the known-draw likelihood, opponent action likelihood, and refill transition. Apply normalized importance weights, resampling when ESS falls below the preregistered threshold. Any approximation that omits proposal correction would change the target and fails the correctness gate.

The key design risk is ancestor-dependent normalization: a particle has a different residual pool and therefore a different probability of proposing racks compatible with the action. The implementation must include that factor in the importance weight or use a proved fully adapted proposal. Validate against exact enumeration on small tile multisets before using the full NWL23 rack space.

## EX-244 package

The single primary intervention is a guided, action-conditioned particle proposal with exact importance correction inside the persistent history-conditioned rack filter. Keep the old static-equity action likelihood at temperature 6, the same 256-particle budget, the same resampling threshold, and the same depth-2 evaluator. Retain the owner-approved exploration allowance: up to 6,000 ms per decision, matched-budget control, five-game screen capped at two hours, and combined 20-game treatment/control confirm capped at four hours. Promotion remains exclusively on the frozen EX-182 1,200 ms court.

**Do not proceed to a strength screen** unless exact toy-state enumeration, tile conservation, hidden-rack non-leakage, resampling, and importance-weight parity all pass. If a mathematically correct guided proposal cannot be implemented within the registered slice, record an implementation failure and move to a new mechanism; do not weaken the target or the test floor.

## Provenance

Only the sequential importance-sampling and resampling mechanisms are adapted from the cited papers. No source implementation, Macondo code, GPL code, or protected tile-frequency table is copied.
