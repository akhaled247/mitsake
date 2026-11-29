# M858 three-family slate after M857 selection correction

**Date:** 2026-11-22. M857's finite-CVaR arithmetic tests passed, but selection was redundant: native `margin_cvar25` and M630/M631 already cover the mechanism. No M858 CVaR transfer is authorized. Search remains the latest valid substantive-family streak (M853/M855 = 2; M854 was a protocol repair). This slate audits code symbols and registered/history outcomes for all candidates before selection. No data or seeds are reserved.

## Independent sequential investigations

### A. First-principles theorist

The resource question is whether to perform a computation whose value depends on what other computations will become useful afterward. A one-step expected-value-of-information (VOI) rule can miss complementary computation sequences: the first observation may have little immediate action value while revealing which second observation will be useful. A two-step decision tree over computations directly tests this possibility. This formulation differs from increasing rollout depth or stopping on confidence intervals.

### B. Adversarial critic

The Compute family has substantial adverse evidence. M412's paired knowledge-gradient allocator had higher independent holdout regret than paired sequential sampling (+1.456, 95% CI [+0.279,+2.645]). M691's one-step Gaussian paired-scenario VOC policy saved nearly all work but failed its synthetic regret gate (+0.3822 regret delta, CI [+0.3443,+0.4215]); heldout remained sealed. M790/M791 confidence stopping saved less than 1% work, while M831/M832 variance allocation failed both Scrabble transfer cohorts. A new “VOC” label is not enough. Any candidate must be a specific structural change that isolates *non-myopic complementarity* with exact enumeration and a fixed total-computation budget, with no reuse/tuning on those outcomes.

### C. Cross-domain researcher

Sezener & Dayan (UAI 2020) distinguish static and dynamic computation value; their dynamic treatment accounts for downstream computations and the eventual action, and evaluates MCTS-domain simulations. Russell & Wefald's metareasoning framework treats computation itself as an action with utility derived from later external choices. Transfer only the finite-horizon computation-tree formulation. Neither source validates a Scrabble sampler or the M412/M691 value models.

### D. Algorithm inventor

Candidate A: exact two-step contingent query planning on a finite hidden-state problem, compared with myopic VOI and the best non-adaptive pair. Candidate B: test downstream move-regret value of M835's exact exchange-conditioned rack posterior despite M840's negligible Brier change; the update is exact but opponent-policy likelihood remains unresolved. Candidate C: fresh calibrated terminal win-probability prediction from H-M743, whose earlier collection failed before label analysis and whose old seed block is retired.

### E. Experimental scientist

Candidate A has a small exact case where the first query with lower immediate action value identifies which distinct second query to use. Enumerate all adaptive and static policies independently from frozen likelihood tables, and test a no-information null plus utility-translation invariance. The proposed discriminator is the dynamic policy's exact terminal value versus the myopic and best-static policies; this is a mechanism/correctness test, not evidence about game frequency. Candidate B needs fresh decision-valued roots and risks repeating belief calibration without a predictive likelihood. Candidate C needs a new label cohort and a reliable collection path; data-derived fit can be tested out of sample but has high acquisition cost.

### F. Performance engineer

Existing symbols include `m843_decision_voi.py` (`evaluate_signal`, `choose_signal`) for exact *one-signal* VOI, and `m691_voc.py` (`estimate_voc`, `paired_scenario_voc`) for a repeated one-step Gaussian posterior approximation and stopping policy. M859 must not wrap or relabel either. Its isolated finite-horizon dynamic program and exhaustive contingent-policy oracle can be checked cheaply without touching search or move generation.

## Candidate comparison and prior-art audit

| Candidate | Primary family | Current code and history | Potential information/strength value | Cost and uncertainty |
|---|---|---|---|---|
| **A. Exact two-step contingent value of computation** | Compute allocation, sampling, and metareasoning | M843 is one-signal VOI; M412's one-step knowledge-gradient was harmful on its frozen reused roots; M691's one-step Gaussian VOC failed on development regret; M790/M791 stopping and M831/M832 variance allocations also failed. M859 tests a distinct finite-horizon mechanism on fresh, exact toy states, not those data. | Medium as a stepping stone: determines whether non-myopic complementarity can repair a specific myopic limitation before attempting a real computation model. Direct playing-strength potential is unproven. | Very low Tier-1 cost; high uncertainty whether a tractable prediction model exists for real Scrabble computations. |
| **B. Decision value of exchange-conditioned rack belief** | Belief state, rack inference, hidden-information modeling | `m835_exchange_belief.py` passed physical-tile parity; M840's persistent exchange-type extension improved Brier by only 0.0435%; M697 joint style/rack inference exceeded per-update limits. Needs a fresh decision-regret design, not another calibration rerun. | Potentially high in positions where exchange choices alter the best reply; no real-opponent likelihood established. | Moderate/high; rare decision reversals and prior-policy mismatch may erase value. |
| **C. Calibrated terminal win-probability surface** | Evaluation, utility, and learned value/policy models | H-M743's model fit never began because collection failed; its 100 seed clusters are retired. The existing fixed Gaussian and binary win-probability objectives are already implemented. | Medium/high if heldout calibration improves how search values score margin and tiles remaining. | High data/integrity cost; prior collector failed, and host/cloud restrictions make a large new cohort uncertain. |

## Selection

Select **A for M859 Tier 1**, primary family **Compute allocation, sampling, and metareasoning** (first substantive family after Search streak 2). M412/M691 are direct negative evidence against myopic approximate VOI, not grounds to repeat those policies. M859 is narrowly designed to ask whether exact non-myopic query complementarity creates value that the one-step estimators miss: fixed two-computation budget, exact discrete likelihoods, exhaustive policy oracle, and no Gaussian fit, stopping threshold, sampled Scrabble labels, or reused result rows. If this mechanism test passes, it establishes only a mathematical stepping stone; a Scrabble transfer still requires a leakage-safe prediction model and fresh equal-compute regret study. If the synthetic query problem does not separate dynamic planning from myopic/static controls, close the direction before any game data.

## External research and provenance

- Sezener & Dayan, “Static and Dynamic Values of Computation in MCTS,” UAI/PMLR 2020, https://proceedings.mlr.press/v124/sezener20a.html. Dynamic computation value accounts for downstream computations and actions. M859's exact two-query example tests only the finite-horizon distinction.
- Russell & Wefald, “Principles of Metareasoning,” *Artificial Intelligence* 49 (1991), https://doi.org/10.1016/0004-3702(91)90015-C. General decision-theoretic rationale for valuing computations by downstream action utility; no Scrabble performance claim.
- Local prior art: M412 paired knowledge-gradient preregistration/results, M691 paired-scenario VOC preregistration/disposition, M843 exploratory one-signal VOI, M790/M791 stopping, M831-M834 stratified allocation. No code or data copied/reused.

## Selection safeguards

M859's pre-implementation prior-art addendum must explain the distinction from M412/M691, pin the conditional independence of random query outcomes, and confirm no M412/M691/M843 data or fixtures are used. Source audit must confirm there is no existing sequential contingent-query planner. No production code, game data, or seeds before that addendum and the source freeze.
