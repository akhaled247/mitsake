# M682 disposition: root allocation development infeasible

**Date:** 2026-11-16  
**Primary family:** Compute allocation, sampling, and metareasoning (substantive streak 1)  
**Status:** Disposed at development feasibility gate; allocator hypothesis unadjudicated.

## Frozen claim and inputs

M682 compared fixed-budget LUCB-style scenario allocation with equal per-action sampling over eight frozen top-equity plays. The oracle was exact one-response terminal-spread value against GreedyAgent. The implementation freeze SHA-256 is `59c77e3b1c755b84a2f76c596a8024be9cb0aed9ac9f3328ffe0091fc9606266`; its file SHA-256 is `7c5bf4e5bbddebb92dc20dd1cab2115740a27e5274306f5eaebb85b34b77ea2f`. The public cohort contains 39 eligible games (19 development, 20 heldout); the first 12 roots per split and their eight actions were frozen before any values. No hidden opponent rack or bag order was serialized.

Tier 1 passed before seed use: five focused tests; 5,000 synthetic adaptive-interval repetitions with 100% joint coverage; and the Amendment 02 fixed-seed scenario audit with 5,000 unique seeds, identical assignments across eight arms, marginal-frequency checks, and lag-1 checks. The selected heldout roots remain unopened.

## Development execution and gate

The first invocation wrote two durable root records, then was interrupted with the result artifact incomplete. Amendment 03 authorized a single continuation over only the remaining selected development roots. It preserved the two existing records byte-for-byte in `M-682_development_interrupted_results.json`; no root was replaced or rerun. The original and continuation freezes remain separate and immutable.

Five of 12 selected development roots were attempted: two completed with exact values and all 20 treatment/control repetitions; three hit the registered exact-oracle 60-second wall cap before allocator samples were run. Seven roots remained unattempted when the continuation stopped. With only two complete roots and seven remaining, the maximum possible completion was nine, below the required 10/12. The continuation was stopped at this deterministic futility point. No regret mean, bootstrap, or allocator advancement statistic was computed. This is a registered feasibility failure, not evidence for or against LUCB allocation.

The amended result artifact has `complete: false`, five root rows, elapsed time about 551.9 seconds, and SHA-256 `56ce96af87d800217faa04f29680dde6b812af7d900e5cfb931cf2d8bfbfef3e`. The preserved pre-continuation checkpoint has SHA-256 `f191af3db880db5fc402965717dc62091cd844e77734e6e53c4ee229e550d135`; continuation freeze SHA-256 is `5732d1c36e592419b46b47c33dd715336161f27303ed6d3b4a7417b709b7a12a`. The public cohort freeze is `f4eacf4318f1e9dd60cc13f6a955160bb57fa4e644518921aaec17f2430e67fc`.

All local seeds 6820201-6820240 are spent and retired. No heldout allocator values were computed or opened; do not rerun, replace roots, or reuse this cohort. No Macondo seed or labels were used. No competitive-strength, production, default, champion, ladder, or EX-182 claim/change follows.

## Diagnosis and what the failure establishes

The exact one-response oracle itself exceeded its registered per-root time cap on three attempted roots. This blocks the preregistered development completion requirement before either allocator is run on those roots. Two roots were computationally tractable, but they cannot establish the registered cohort-level claim. The result therefore says nothing about the relative quality of adaptive versus uniform allocation.

The implementation's wall check is cooperative: it runs at exact branch visits, so it cannot preempt a single expensive response operation. The 256-evaluation rollout protocol also has no overall wall budget. These are execution-control limitations, not permission to relax the fixed call budget or to call partial data a strength result. Any future compute experiment needs an externally enforced deadline and per-stage progress accounting, frozen before new data.

## Research diversity and next route

Compute allocation family streak is 1. The next substantive experiment is selected by the three-family slate in `M-682_post_disposition_research_slate.md`: Search structure and endgame solving, using a shared public-information-set Monte Carlo search as a scalable response to the strategy-fusion gap observed in M675. This is a new algorithmic question and will use fresh states; M682 outcomes and seeds will not be reused.
