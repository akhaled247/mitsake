# M745 three-family research slate

**Date:** 2026-11-20. M743/M744 did not yield a substantive mechanism result. M742's Search-family attempt was a full sampled-tree compilation followed by a full sequence-form LP; it failed the Scrabble feasibility cap without component diagnostics. The Search streak remains 1. No M743 partial data, M744 fixture, M742 fixture, or closed seed block is eligible for reuse.

## Independent investigations

### A. First-principles theorist

The decision problem is a finite partially observed stochastic game once a rollout horizon and terminal evaluator are fixed. Enumerating every legal action sequence before solving may be an unnecessary representation choice: a restricted strategy set plus a best-response oracle can expose only currently useful sequences. This helps only if best-response generation and tree traversal cost less than full compilation. Scrabble's score-spread utility is zero-sum if both players receive opposite final spread; any non-zero-sum utility invalidates this transfer.

### B. Adversarial critic

M742's timeout does not identify its bottleneck. A restricted-game solver could add LP iterations and repeated traversal, making it slower. Double-oracle can require exponentially many iterations in some games, and a broad equilibrium support may eliminate any advantage. Reject the idea if it does not preserve exact values on perfect-recall games, if best-response support expansion is invalid, or if it reduces LP size without reducing total work on the registered sparse-support fixtures.

### C. Cross-domain researcher

Sequence-form double-oracle methods solve a restricted game, then add best-response sequences while maintaining a valid restricted game; source results showed gains in sparse-support search games but not consistently in poker variants. The transfer is therefore conditional on sparse equilibrium support and cheap best responses. A 2024 lower-bound result warns that double-oracle iteration count can be exponential for some zero-sum games, so a bounded work cap and dense-support negative controls are mandatory. Separately, Bayesian top-two probability allocation is a concrete Compute-family alternative for root rollouts; M415's inconclusive result lowers its immediate expected information value. A rack-action posterior is the Belief-family alternative, but M697/M739 indicate serious runtime and model-misspecification risks.

### D. Algorithm inventor

Candidate: restricted-sequence extensive-form double-oracle (RS-DO). Start with a small legal action subset per information set, solve the restricted sequence-form game, compute each player's full-game best response against the restricted opponent realization plan, and add only response sequences required to form a valid restricted game. Stop at exact zero exploitability or a hard cap. Preserve deterministic, lexicographic tie-breaking to avoid accidental churn. Compare against the M742 full compiler/LP on newly generated finite trees, and later against a fresh public Scrabble fixture only if Tier 1 passes.

### E. Experimental scientist

Use generated imperfect-information trees with independent perfect-recall checks, exact full sequence-form values, sparse- and dense-support strata, fixed RNG seed, and identical payoff/action traversals. Primary feasibility metric: total terminal/action expansions until exact value parity, with LP dimensions and elapsed time secondary. Falsify if any value/legal-support parity fails, if the median expansion ratio is not below 1 on sparse-support cases, or if dense controls exceed the hard cap. Never interpret this mechanism-only test as competitive strength.

### F. Performance engineer

M742 used SciPy HiGHS and a dense sequence-form payoff matrix. Restricted support can reduce LP dimensions and matrix memory, but Python tree traversal and matrix allocation may dominate. Count node/edge visits and LP nonzeros separately; enforce process timeout/RSS. A faster LP alone is not enough if the oracle adds more work.

## Candidate comparison

| Candidate | Primary family | Falsifiable mechanism | Evidence / information value | Cost and uncertainty |
|---|---|---|---|---|
| A. Restricted-sequence double-oracle subgame search | Search structure and endgame solving | Sparse-support exact subgames reach full-game value with fewer compiled payoff/LP entries and bounded total expansions; reject on parity failure or no work reduction | Directly tests a structural alternative to M742's failed full compile. Strongest potential if realistic subgames have sparse equilibrium support. | High implementation cost; M742 timeout bottleneck is unknown; worst-case iteration count can be exponential. |
| B. Bayesian top-two rollout allocation | Compute allocation, sampling, and metareasoning | At fixed evaluator calls, posterior probability-of-best allocation lowers independent holdout simple regret versus paired sequential and uniform allocation | Well-defined move-identification objective and external theory; M415 was inconclusive/adverse, so a materially new posterior/noise model is needed. | Moderate cost; assumes an adequate posterior over correlated move values. |
| C. Action-conditioned rack posterior with calibrated likelihood | Belief state, rack inference, hidden-information modeling | Fresh heldout rack-composition Brier improves over uniform unseen-tile sampling without a support-collapse or latency failure | Could improve opponent bingo/rack-risk estimates; M697 runtime and M739 action-model evidence make expected value uncertain. | High data/collector cost; severe likelihood misspecification and Windows collection risk. |

## Selection

Select **A, RS-DO, as M745**. It addresses the largest currently evidenced architectural risk—full scenario-tree compilation is infeasible under the observed cap—through a distinct restricted-support solver rather than more depth or rollout trials. M742 did not diagnose the bottleneck, so M745's first experiment is deliberately a new synthetic mechanism test that measures traversal and LP work separately. The choice is falsified if the restricted method fails exact parity or cannot save total work on sparse-support games. No Scrabble fixture or competitive seeds are authorized before the frozen synthetic gate passes. Primary family: Search structure and endgame solving (streak 2 if M745 reaches a substantive algorithm result); the following new hypothesis must then use a different primary family.

## External source transfer and provenance

- Bošanský et al., “Double-oracle Algorithm for Computing an Exact Nash Equilibrium in Zero-sum Extensive-form Games,” AAMAS 2013 / JAIR 2014, primary PDF: https://www.cs.utep.edu/kiekintveld/papers/2013/bklcp-DO.pdf. Mechanism: solve restricted sequence-form game; add best-response sequences while maintaining a valid restricted game. Original evaluation: pursuit-evasion search and simplified poker; gains depended on support structure. No code or data copied. Transfer assumption: short-horizon Scrabble subgames have sparse enough equilibrium support and affordable best-response traversal.
- Zhang & Sandholm, “Exponential Lower Bounds on the Double Oracle Algorithm in Zero-Sum Games,” IJCAI 2024, https://doi.org/10.24963/ijcai.2024/336. Mechanism/result: adversarial examples show exponential iteration counts under specified tie-breaking assumptions. Use as a required failure-mode warning, not evidence against all instances. No code/data copied.
- Russo, “Simple Bayesian Algorithms for Best-Arm Identification,” Operations Research 2020, https://doi.org/10.1287/opre.2019.1911. Top-two probability sampling is the Compute-family alternative; no code/data copied. Its best-arm assumptions would need adaptation to correlated paired Scrabble rollouts.

No license permits copying beyond cited ideas; implementation is original. No Macondo seeds are reserved. Next fresh Macondo seed remains 20297180. No defaults/champion/EX-182 changes.
