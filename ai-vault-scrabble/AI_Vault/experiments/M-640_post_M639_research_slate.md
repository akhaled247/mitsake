# M640 post-M639 research slate

**Date:** 2026-11-15. M639's primary family was Belief state, rack inference, and hidden-information modeling; its substantive streak is now 2, despite collection infeasibility. Under `docs/spec/RESEARCH-DIVERSITY-POLICY.md`, the next substantive hypothesis must use a different family. Compare three distinct families before routing.

## Evidence and constraint

M639's frozen full-game control produced eight complete games and one partial in 7,200.36 seconds under the 1,200-second Macondo helper context. It did not estimate strength. The traces establish that full-game collection at this exact workload is infeasible at the registered two-hour cap; changing the budget inside M639 is prohibited. M638's 16-ply collection completed 40 games in 760.01 seconds with a 12-second helper context, which supports bounded predictive experiments but does not make the two workloads comparable for strength.

## Candidate slate

| Candidate | Primary family | Falsifiable mechanism | Evidence, information value, and potential impact | Cost and uncertainty |
|---|---|---|---|---|
| A. Learn the value of rack leave in the choice likelihood | Data, opponent characterization, empirical behavioral models | For high-bag legal plays, use softmax((score + gamma * leave_value)/6), where gamma is fit on training games from a frozen grid; test once on disjoint games against the confirmed T6-equity likelihood (gamma=1). | M632/M638 support phase-conditioned equity choice prediction, but assume Mitsake's current NWL23 leave values are calibrated to Macondo's choices. This isolates the unexplored score/leave tradeoff and could improve later rack inference without treating predictive fit as strength. | Existing M632 replay already reconstructs legal alternatives, scores, and static equities; on the NWL23 KLv2 path, equity minus score recovers leave value. A 16-ply cohort is feasible. Predictive improvement alone is not stronger play. Medium cost, moderate uncertainty. |
| B. Pilot-adaptive shared-rack sampling on broad legal roots | Compute allocation, sampling, and metareasoning | The M636 pilot-allocation mechanism reduces root simple regret at fixed value-call budget on legal Scrabble roots when the state cohort is selected by a broad, preregistered action-count range, avoiding M637's empty 4-12-action cohort. | M636 passed its synthetic covariance/gap gates, but M637 found zero states before any real value evaluation. A well-powered legal-root test could bridge that gap and inform search allocation. | Requires fresh root construction, independent reference values, and careful separation of discovery/confirmation. M636/M637 are close lineage, so the mechanism must materially change the legal-root sampling design. Medium-to-high cost, high uncertainty. |
| C. Public-history shared-action search | Search structure and endgame solving | At legal hidden-rack roots, a shared-public-history search reduces exact-oracle regret relative to independent determinization at the same node budget. | Would test a structural alternative to fixed shallow search and could address hidden-information errors beyond a better likelihood. | M628 retained only 3/20 eligible groups and M618 found no fusion in standard depth 2. High sensitivity and runtime risk; needs a new legal-state construction before implementation. |

## Selection

### Selection correction before preregistration

The initial score/equity policy-mixture version of candidate A is withdrawn before preregistration: M615 already tested an online mixture of score/equity softmax archetypes and missed its +0.02 nats/play advancement gate (+0.00979, 95% CI [-0.05568,+0.09683]). Do not repeat or retune that mixture.

Select the revised **A**, primary family Data/opponent characterization. The new mechanism estimates a continuous coefficient on leave value while holding phase and temperature fixed; it does not mix policy archetypes or refit the phase map. The code audit confirmed M632's scorer reconstructs every legal play from the Macondo rack and records both move score and static equity. On NWL23's KLv2 evaluation path, equity is score plus leave value, so the leave term can be isolated as equity minus score. Use fresh seeds beginning at 20270983; do not use M639 traces or M638 labels/outcomes. Freeze gamma grid, game-disjoint train/validation split, log-score metric, coverage, and compute criteria before collection. A predictive pass authorizes only a separately preregistered transfer experiment, never a strength or promotion claim.

No M640 code or seeds have been reserved. M640 changes primary family from Belief to Data/opponent characterization; route the following substantive experiment according to its disposition and the diversity policy.
