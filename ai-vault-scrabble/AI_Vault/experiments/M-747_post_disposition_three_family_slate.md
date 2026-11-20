# M747 post-disposition three-family slate

**Date:** 2026-11-20. M746's proxy cost-space world compression completed 240 synthetic cases but failed practical advancement: its smooth-stratum gain was small and mixed-stratum gain was absent. Do not retune or reuse M746's matrices. Compute streak=1. Compare three different primary families before selecting.

## Sequential divergent investigations

### A. First-principles theorist

A root move is chosen before the opponent rack is known. Scalar static equity averages across racks and may hide a move that is best in a meaningful subset of opponent-rack states. Candidate generation can preserve such conditional alternatives while still spending the expensive response evaluator on a fixed-width support. This is distinct from M746, which compressed worlds using a proxy signature while retaining the action set.

### B. Adversarial critic

World-specific rankings can be noisy estimates and can overselect actions that win narrowly in rare racks. M726's missing-twelfth mechanism was inactive because control width was already capped; M744's Pareto support was never value-tested. A new selector must be compared at exactly the same support width and evaluation calls, use independent validation worlds, and retain a static-equity anchor. Reject if conditional coverage fails to reduce heldout regret or merely selects high-variance actions.

### C. Cross-domain researcher

Problem-driven scenario optimization evaluates decisions by their consequences across scenarios, rather than using uncertainty-space similarity alone. The M746 CSSC-inspired prototype used cost-space representatives and achieved only a small smooth-regime gain, showing that compression is not enough under proxy noise. The opposite transfer is to preserve actions that rank highly across distinct hidden-state scenarios, then validate them out of sample. Prior work in Pareto search (NSGA-II) supports preserving alternatives with different tradeoffs, but M747's descriptor is scenario-conditional action rank, not a fixed score/leave/exposure objective vector.

### D. Algorithm inventor

Candidate A is a conditional-rank coverage selector: on a fixed pilot rack-world set, compute a frozen cheap root value for every move; repeatedly add the move that covers the most previously uncovered world/top-rank pairs, tie-breaking by average pilot value, static equity, then stable move ID. Always seed the support with the static-equity maximum. This is deterministic and bounded by support width.

### E. Experimental scientist

Use fresh public roots split by source-game cluster before any validation values are opened. Treatment/control share legal actions, pilot worlds, and width; each gets the same expensive evaluation calls. Evaluate actions on disjoint heldout worlds and compute root-equal simple regret against a frozen full candidate-pool reference. Require a minimum effect and a cluster-bootstrap interval. Report rank coverage, support overlap, and gains by hidden-world dispersion. Pilot values never become validation labels.

### F. Performance engineer

The selection needs only an action-by-pilot-world value table and an incremental coverage counter; its cost is O(actions × pilot worlds + support width × actions × pilot worlds) without search-tree expansion. The likely bottleneck is producing pilot values, not selecting the support. Measure pilot evaluator cost separately and include it in equal-wall feasibility.

## Candidate comparison

| Candidate | Primary family | Mechanism and falsifier | Evidence and information value | Cost and uncertainty |
|---|---|---|---|---|
| A. Hidden-world conditional-rank coverage for root support | Root candidate generation and action support | Keep moves that are top-rank across distinct pilot rack worlds at fixed width; falsify on equal-call heldout regret or cost failure. | Directly tests whether scalar action averaging discards useful conditional moves. M726 support extension was inactive; M744's separate Pareto rule never reached value evaluation. High decision leverage if supported. | Moderate; depends on pilot rank stability and legal-state evaluator cost. |
| B. Confidence-calibrated opponent-rack posterior with abstention | Belief state, rack inference, and hidden-information modeling | Use action-likelihood posterior only when heldout calibration and ESS gates pass; otherwise use the public-uniform prior. | Addresses M697 runtime and M739 log-likelihood failures with explicit uncertainty fallback, but still depends on a valid action model. | High data and runtime cost; calibration benefit uncertain. |
| C. Risk-conditioned terminal value from lead and remaining tiles | Evaluation, utility, and learned value models | Estimate win probability/utility conditional on score and remaining tiles, then compare to linear spread at equal compute with a spread noninferiority guard. | M743's calibration cohort failed before model fitting; its core question remains open, but reliable fresh-game data collection is required. | Medium/high; Macondo helper instability and model-transfer risk. |

## Selection

Select **A, hidden-world conditional-rank coverage, as M747**. It explores Root candidate support, differs materially from M744's score/leave/exposure Pareto front and M746's scenario compression, and can first be tested with an exact synthetic rank oracle before any Scrabble data. The principal uncertainty is whether cheap pilot rankings predict deep value rankings. Register a disjoint pilot/heldout protocol and a hard equal-compute cap before implementation. No M746 values or fixtures are reused. No Macondo seeds are reserved.

## Source transfer and provenance

- Keutchayan, Ortmann, and Rei, “Problem-Driven Scenario Clustering in Stochastic Optimization,” arXiv:2106.11717v1, https://arxiv.org/abs/2106.11717v1. Transfer insight: scenario decisions should be evaluated by downstream objective consequences. M747 transfers this principle to conditional action rank coverage; source algorithms/results are not evidence of Scrabble strength. No code or data copied.
- Deb et al., “A Fast and Elitist Multiobjective Genetic Algorithm: NSGA-II,” IEEE TEC 2002, https://doi.org/10.1109/4235.996017. Transfer is limited to preserving non-dominated alternatives; M747's selection criterion is rank coverage across hidden worlds, not NSGA-II's objective-space nondominated sorting. No code/data copied.

No promotion gate, seed definition, champion, production default, or EX-182 rule changes. Next fresh Macondo seed remains 20297180.
