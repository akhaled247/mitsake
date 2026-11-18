# M650 preregistration: persistent rack/style belief preflight

**Date:** 2026-11-15. **Primary family:** Belief state, rack inference, and hidden-information modeling (family streak 1). **Current phase:** local Tier-1 math/feasibility preflight only; no Macondo seeds reserved.

## Hypothesis

Macondo's observed actions contain evidence about a stable within-game action-likelihood style as well as its current rack. A posterior that carries a finite latent style distribution across multiple actions, while propagating hidden-rack particles through known plays and without-replacement refill draws, can yield better hidden-rack composition predictions than a one-action posterior with a fixed coefficient. The algorithm samples rack trajectories but marginalizes the finite style variable exactly per trajectory.

The fixed style support is `gamma ∈ {1.0, 1.25}`, equal prior, with phase temperature fixed at T6 for the high-bag training domain. These values are frozen from prior action-prediction work; M650 will not refit them. M642's fixed-gamma one-action rack transfer was inconclusive and missed its uniform guardrail. M649 was a reply-policy strength screen and is not a source of M650 labels or tuning values.

## Transfer mechanism and assumptions

For rack trajectory `r` and style `g`, maintain normalized log posterior `log p(g | r, a_1:t)`. On a new observed action, update each style component by adding `log p(a_t | r_t, g)` and renormalizing. The trajectory's incremental marginal action likelihood is `sum_g p(g | r, a_1:t-1) p(a_t | r_t, g)`; use that value in the particle weight. Rack-state transitions remove publicly observed played tiles and sample the hidden refill from the residual unseen multiset without replacement. Known draws by the search player must be conditioned exactly as in the existing persistent filter.

This assumes the discrete style is stable over one game, the action likelihood is correctly normalized over legal actions, and the rack-transition proposal has an exact probability correction. If those assumptions fail, predictive performance may not improve. The method is not a game-strength claim.

## Tier 1: exact finite-state preflight

Implement a pure log-space finite-style updater. Verify it against brute-force enumeration for one- and multi-observation sequences, including unequal likelihoods, zero-support styles, very small probabilities, normalized posterior mass, and agreement between cumulative marginal evidence and direct summation over style assignments. Add a tiny without-replacement rack-transition fixture that enumerates every physical draw and verifies probability mass, tile conservation, and the existing persistent-filter transition convention. The pure style unit must have no dependency on M641/M642/M649 data. This subcomponent passed five focused tests; it is archived in `M-650_tier1_results.md` and `M-650_tier1_freeze.json`. The full particle/style trajectory oracle remains the next gate.

Pass requires all exact identities within 1e-12 (probability normalization within 1e-12), no NaN/infinite normalized weights, and valid behavior when one style has zero support. Failure rejects the implementation as incorrect; do not collect external games.

## Conditional next phase (requires Tier-1 pass and a new freeze)

Only after the local gate passes, implement the opt-in joint update in the persistent rack filter and preregister a fresh Macondo predictive cohort before reserving seeds. Proposed cohort: NWL23 Macondo v0.13.9 `SIMMING_BOT`, seeds **20271228-20271267**, 40 games with a 16-ply cap and 12-second helper context; at most one label-blind eligible target per game after at least two observed opponent plays. Require at least 30 distinct eligible games, all target predictions frozen before true-rack labels are read, complete legality/tile-transition/rack-isolation checks, and no retries/replacements/pooling. Control is the existing one-action fixed gamma=1.0 posterior; treatment is persistent exact style marginalization; uniform unseen composition is the guardrail.

The conditional primary endpoint will be game-cluster mean normalized rack-composition Brier difference (treatment minus fixed-gamma control), with a two-sided 95% game-cluster bootstrap interval. Advancement requires mean <= -0.00001, upper endpoint <0, and treatment-minus-uniform mean <=+0.00010; evidence against requires lower endpoint >=0 with integrity/support passed. Other outcomes are inconclusive. These thresholds and this cohort remain conditional until the implementation, runtime, and scorer are separately frozen; do not reserve seeds or inspect rack labels on this preregistration alone.

## Falsification, compute and continuation

An exact Tier-1 mismatch falsifies the implementation, not the Bayesian hypothesis. If correct integration cannot preserve the existing transition invariants or meet the preregistered offline prediction budget, stop before labels and classify it as infeasible. On a valid predictive pass, a separate strength experiment is required before any search integration or default/champion change. No data, outcome, or seed from M641, M642, M649 or their prior cohorts may be reused for fitting or confirmation.

## Source transfer record

Doucet, de Freitas, Murphy, and Russell, “Rao-Blackwellised Particle Filtering for Dynamic Bayesian Networks,” UAI 2000, https://www.cs.ubc.ca/~murphyk/Papers/rbpf_uai00.pdf. The paper samples a high-dimensional state and exactly marginalizes a tractable conditional component, with sequential likelihood updates and resampling to control degeneracy. It assumes a valid state-space factorization and exact conditional filter; its demonstrations are not Scrabble. M650 transfers only exact finite-style marginalization conditional on sampled rack trajectories. No external code is copied; the paper is attributed as methodological provenance.
