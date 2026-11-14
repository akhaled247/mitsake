# Session 241 checkpoint — M-412 paired knowledge-gradient allocator

## Verified baseline

M-407 remains a no-go for equal-compute strength inference because its frozen compute gate failed. M-380 no-go remains. M-409 fixed a legacy missing deadline check but its high-ceiling mechanism gate failed. M-410 did not support early-phase paired-sequential transfer; M-411 found no registered phase interaction. No champion, production default, or EX-182 promotion criterion changed. Next game seed pointer remains 20267135.

## M-412 result

M-412 evaluated a paired knowledge-gradient (PKG) rule: after two common initial rack worlds, allocate each paired candidate-vs-baseline evaluation to maximize an approximate one-step expected terminal maximum. It uses pooled empirical variance and a flat-normal mean approximation. These are heuristic assumptions; no normality, confidence, or optimality guarantee is claimed.

The four arms (independent uniform, paired uniform, paired sequential, PKG) each received exactly 96 candidate-world evaluations on the same 30 M-411 public roots. Each root used 128 independent shared holdout worlds. All stream-disjointness, exact-budget, and result checks passed. Root counts were 10/phase. Maximum root runtime 85.99s; total summed root runtime 1,155.5s; no cap exceeded.

Primary PKG-minus-paired-sequential mean regret was +1.456 points; ten-game cluster bootstrap 95% CI [+0.279,+2.645]. PKG was worse on average in early (+0.834), middle (+2.402), and late (+1.133) roots. Registered gate failed adversely. Reject this specific rule; do not tune it on M-411 roots or advance it to a screen. This does not falsify all uncertainty-directed or adaptive best-arm allocation.

A preregistered retrospective replay of the exact M-412 holdout worlds reproduced every archived candidate mean within 1e-8. Across roots, mean challenger-difference correlation was +0.504 (range +0.273 to +0.707); the ratio `Var(Vj−V0)/(Var(Vj)+Var(V0))` averaged 0.473. This supports dependence as a plausible KG model misspecification, not a causal result. Procedure, undefined-correlation handling, and preserved runner failures are documented in the covariance diagnostic report and progress journals.

## Artifacts

- Preregistration: `experiments/M-412_paired_knowledge_gradient_allocator_preregistration.md`
- Source/input freeze: `experiments/M-412_implementation_freeze.json`
- Raw result and per-root flushed progress: `experiments/M-412_paired_knowledge_gradient_allocator_results.json` and `.progress.jsonl`
- Report and manifest: `experiments/M-412_paired_knowledge_gradient_allocator_results.md`, `experiments/M-412_analysis_manifest.json`
- Runner: `mitsake/scripts/m412_paired_knowledge_gradient_allocator.py`
- Covariance diagnostic preregistration, initial and continuation freezes, raw journals/results/report, and runner: `experiments/M-412_covariance_replay_diagnostic_*` and `mitsake/scripts/m412_covariance_replay_diagnostic.py`
- External primary method sources: Frazier, Powell & Dayanik (2011), https://epubs.siam.org/doi/10.1137/070693424 ; correlated-normal extension (2009), https://pubsonline.informs.org/doi/10.1287/ijoc.1080.0314

## Continuation

Next research action: preregister a dependence-aware allocation comparison on a new public-position cohort. Preserve per-world candidate vectors, compare against paired sequential under equal candidate-world budgets, and use independent holdout worlds. Frazier, Powell & Dayanik's correlated-normal KG models a correlated multivariate-normal belief over alternative means; that prior dependence is not the same as the empirical rack-conditioned return covariance measured here. Do not tune on M-411/M-412 roots. A passing move-identification diagnostic still requires fresh-position replication before strength work. Competitive claims still require a separate fresh-seed screen with unchanged compute, non-crushing, M-310, and promotion gates.

Reproduce from `mitsake/` with the command in `experiments/M-412_paired_knowledge_gradient_allocator_results.md`. The registered output path already exists; use a separately preregistered new cohort and destination for further measured work.
