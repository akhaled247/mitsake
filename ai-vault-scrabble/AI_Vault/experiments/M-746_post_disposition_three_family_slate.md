# M746 three-family research slate

**Date:** 2026-11-20. M745's Search-family restricted double-oracle implementation failed exact value parity on synthetic case 60. Search-family streak is 2, so M746 must differ. Preserve the M745 failure and do not use its seed-74501 cases. No M744 source cohort or fixtures may be reused.

## Independent investigations

### A. First-principles theorist

The engine estimates a move's expected value over hidden opponent racks and refill outcomes, then pays for deeper response evaluation on sampled worlds. The expensive object is often the action-by-world value table. A cheap proxy can partition worlds by how they change the relative value of candidate moves; a small set of weighted representative worlds may preserve the downstream choice better than uniform world subsampling. The mechanism is useful only if proxy construction costs much less than the deep evaluations it replaces.

### B. Adversarial critic

Proxy-similar worlds may have different legal bingo replies or nonlinear terminal outcomes. A cluster medoid can hide a rare rack that reverses the best move; cluster weights may amplify that omission. M415 found no supported Top-Two Probability advantage, and M484's 32-world posterior choice showed no screen signal against a full-depth-2 128-world reference. Those results warn that sampling sophistication alone does not improve choices. Require independent full-world holdouts, track rare high-impact worlds, and reject if decision regret or p95 cost worsens.

### C. Cross-domain researcher

Keutchayan, Ortmann, and Rei's problem-driven cost-space scenario clustering chooses scenario representatives based on downstream objective values, not distance in raw uncertainty space. In Scrabble, candidate plays are the decisions, hidden rack/refill worlds are scenarios, and a cheap action-conditioned proxy vector supplies the cost-space signature. Their tests concerned two-stage network design and facility location, not games or Scrabble; the transfer is only the representation principle. M746's smallest test compares this compression against uniform subsampling using exact synthetic payoff tables.

### D. Algorithm inventor

Candidate mechanism: proxy cost-space medoid sampling. Compute an inexpensive per-action proxy vector for each public-conditional hidden world, partition worlds by L1 distance between vectors using deterministic farthest-first medoids, then evaluate the frozen deeper continuation on each medoid and weight it by its cluster mass. This differs from M741's event-key coupling and M415's sequential allocation: M746 changes which worlds receive expensive evaluation using action-value signatures.

### E. Experimental scientist

Use generated finite worlds with paired cheap-proxy and exact-payoff matrices, fixed matrix dimensions and RNG. The primary mechanism outcome is selection regret against the full exact world mean at a fixed representative count, compared with uniform sampling at the same count. Freeze the proxy-noise regimes, medoid initialization, tie-breaking, and all sampling seeds. Include a rare-catastrophe stratum that can falsify the assumption that proxy clustering preserves strategically important tails. Later Scrabble roots and confirmation worlds must be disjoint.

### F. Performance engineer

Cost-space clustering requires O(actions × worlds) cheap proxy work plus pairwise distance/assignment costs. Restrict the root action pool and use deterministic farthest-first medoids to avoid a general MIP solver. Measure proxy calls, distance operations, deeper evaluator calls, wall time, and peak RSS separately. If the cheap pass costs as much as the deep calls saved, the method is not useful online.

## Candidate comparison

| Candidate | Primary family | Mechanism and falsifier | Evidence / expected information | Cost and uncertainty |
|---|---|---|---|---|
| A. Action-value cost-space scenario compression | Compute allocation, sampling, and metareasoning | Cluster hidden worlds by cheap action-conditioned value signatures; use weighted medoids for deeper search. Falsify if equal-call heldout regret is not lower than uniform subsampling or proxy overhead erases the savings. | Directly probes whether hidden-world sampling can preserve decisions with fewer costly continuations. M415 and M484 provide cautionary counterevidence for other sampling methods, so this is a substantive mechanism test. | Moderate; proxy ranking may miss nonlinear replies and rare rack tails. |
| B. Cross-world rank-coverage root support | Root candidate generation and action support | At fixed support width, include moves that rank highly in distinct hidden-world strata, rather than only by aggregate static equity. Falsify on equal-call independent-world regret. | Could retain actions whose value is conditional on opponent rack; distinct from M744's deterministic score/leave/exposure Pareto front. | Moderate; world-specific ranks may be noisy and correlated with static equity. |
| C. Confidence-gated opponent-rack posterior | Belief state, rack inference, hidden-information modeling | Use an action-likelihood posterior only when heldout calibration/ESS gates pass; otherwise revert to uniform unseen-tile mass. Falsify if Brier or decision regret fails to improve over uniform. | Could address M697 support collapse and M739 misspecification by calibrating an explicit abstention region. | High; M697 runtime failures, M739 adverse log likelihood, and collection risk. |

## Selection

Select **A: action-value cost-space scenario compression** as M746. It opens a Compute-family region after two Search-family substantive runs, has a direct exact synthetic oracle, and tests a different lever from adding search depth or changing root action geometry. The evidence value is high even if it fails: it will distinguish whether proxy action-value signatures preserve decision-relevant uncertainty. First preregister and implement the synthetic mechanism test. A pass authorizes only a separate fresh Scrabble-root feasibility/regret study, not a strength claim or seed use under the current preregistration.

## External source transfer and provenance

- Julien Keutchayan, Janosch Ortmann, Walter Rei, “Problem-Driven Scenario Clustering in Stochastic Optimization,” arXiv:2106.11717v1, submitted 2021-06-22: https://arxiv.org/abs/2106.11717v1. Mechanism: evaluate scenario-specific candidate solutions on other scenarios to form an objective/cost matrix, then cluster/choose representatives to minimize implementation error on the original scenario set. Original tests: stochastic network design and facility location. Scrabble transfer: legal moves serve as candidate solutions; hidden rack/refill worlds are scenarios; cheap action-conditioned proxy values define cost-space signatures; deep rollout holdout regret is the implementation-error metric. Assumption: proxy cost similarity preserves deep decision ordering well enough. The paper's results do not establish this transfer. No code or data copied.
- Boris Defourny, Damien Ernst, Louis Wehenkel, “Scenario Trees and Policy Selection for Multistage Stochastic Programming Using Machine Learning,” INFORMS Journal on Computing 25(3), 2013: https://doi.org/10.1287/ijoc.1120.0516. Transfer note: the paper selects scenario-tree-derived policies by out-of-sample simulation; M746 likewise uses a separate full-world holdout to judge compressed-world decisions. Its learned-policy procedure is not imported.
- M415 Top-Two Probability and M484 posterior depth-2 regret results are cited only to set a falsifiable prior and avoid repeating their mechanisms; no results, roots, values, or seeds are reused.

No Macondo seeds are reserved; next fresh seed remains 20297180. Champion, production defaults, EX-182, and benchmark definitions remain unchanged.
