# M747 preregistration: hidden-world conditional-rank action support

**Date:** 2026-11-20. **Primary family:** Root candidate generation and action support (streak starts at 1 after Compute=1). **Secondary:** hidden-information and compute. **Study class:** synthetic mechanism isolation; no strength claim.

## Question and hypothesis

Does a fixed-width root support chosen to cover actions that rank highly in distinct hidden-rack worlds reduce equal-compute decision regret versus a scalar-equity top-K support?

**Hypothesis:** If cheap pilot values preserve useful conditional rankings, greedy coverage of world/top-3 rank pairs will retain moves that scalar averaging omits and reduce heldout regret at fixed support width and fixed expensive-call budget. Falsify if heldout regret does not improve under the registered synthetic noisy-rank regimes or the mechanism exceeds its pilot-compute cap.

This is distinct from M744's Pareto selection on score/leave/exposure components and M746's selection of representative worlds. No M744/M746 data, fixtures, or source frames are used.

## Arms

- **Support width:** K=12 actions from a fixed legal pool of 64 actions; all move IDs unique.
- **Pilot scenarios:** 16 worlds. Generate a 64x16 pilot matrix and a separate 64x128 deep-value matrix per synthetic root.
- **Control:** top 12 by mean pilot value; ties by static-equity value then stable action ID.
- **Treatment:** seed support with the maximum static-equity action. For each action, mark its exact `(world, rank-slot)` pair for each slot 1-3 where it appears in that world's pilot top 3 (ties by stable ID). Iteratively add the action covering the most not-yet-covered pairs; ties by mean pilot value, then static equity, then stable ID. Stop at K=12.
- Both supports receive exactly 12x128 deep-value entries for validation. Select the best deep-value mean within each support. The reference best action is the maximum full 128-world deep-value mean among all 64 candidates; reference calculations are offline and shared across arms.
- Primary metric: treatment-minus-control support simple regret, where regret is reference best mean minus the selected action's 128-world deep-value mean. Negative favors treatment.

## Tier 1 synthetic suite

Generate 240 independent roots using PCG64 `SeedSequence([74701, case_index, child])`, 80 in each of three regimes. Each root has 16 latent world types. Child 0 generates action means `mu[a] ~ N(0,1)`, action/type effects `E[a,s] ~ N(0,0.7)`, and type probabilities `p ~ Dirichlet(1,...,1)`; exact conditional values are `V[a,s]=mu[a]+E[a,s]`. Child 1 draws 16 pilot world types independently from `p` and pilot noise. Child 2 draws 128 independent heldout world types from `p` and deep-evaluation noise. Child 3 generates static equity `mu[a]+N(0,0.75)`. Stable-rank pilot values are `V[a,s_p]+N(0,0.25)`; Moderate-noise uses SD 1.0; Rank-reversal uses `-V[a,s_p]+N(0,0.5)`. Heldout deep values are `V[a,s_h]+N(0,0.15)`. Action IDs are 0-63. No heldout deep value is passed to either support selector. Pilot ranking ties resolve by lower action ID.

For each root, report support overlap, conditional top-3 pair coverage, static-equity anchor inclusion, treatment/control regret, pilot operations, and elapsed time. Use 10,000 paired-root bootstrap replicates per regime with PCG64 `SeedSequence([7470101, regime_index])`. Require deterministic repeat parity and exact K support cardinality.

## Advancement and falsification

The mechanism advances only if treatment-minus-control mean regret is <= -0.25 with a paired bootstrap 95% upper endpoint <0 in both Stable and Moderate regimes. Rank Reversal is a stress stratum; report it separately and falsify broad robustness if its treatment harm is >=0.5 with a 95% lower endpoint >0. Support legality/uniqueness and anchor inclusion must pass every root. Pilot selection work is charged; no hidden evaluator call may be excluded.

If any correctness invariant fails, stop and retire all 240 roots. If Stable/Moderate advancement fails, no Scrabble root study is authorized under this registration. Do not tune top-rank depth, K, noise, or tie rules on this suite. A pass permits only a separately preregistered fresh Scrabble feasibility study with source-game-clustered roots and disjoint deep-value worlds; it does not authorize promotion or strength claims.

## Provenance and authority

Source transfer and limitations are recorded in `M-747_post_disposition_three_family_slate.md`. No external code/data copied. M744/M746 data are prohibited. No Macondo seeds, Scrabble fixture, hidden-rack labels, champion/default changes, or EX-182 changes. Freeze implementation and generator hashes before running any registered synthetic root.
