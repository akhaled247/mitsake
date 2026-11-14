# M-324 results: reduced particle budgets

**Disposition: predictive fit survives at 8 worlds, but no tested budget passes the native feasibility gate. Do not use this posterior for a strength panel or change production defaults.** The M310/M314 live replies are reused discovery data; M324 contains no independent strength evidence.

## Frozen predictive fit

All three budgets completed all 218 recorded replies across 20 game-group folds. Each fold selected temperature τ=3, and all folds improved held-out log likelihood over fixed τ=6.

| Worlds | Mean log-likelihood delta vs τ=6 / reply | Game-cluster bootstrap 95% CI | Positive folds | τ selected in folds | Offline wall time |
|---:|---:|---:|---:|---:|---:|
| 8 | +0.460 | [+0.388, +0.530] | 20/20 | τ=3: 20 | 178.1 s |
| 16 | +0.472 | [+0.402, +0.541] | 20/20 | τ=3: 20 | 345.6 s |
| 32 | +0.484 | [+0.416, +0.551] | 20/20 | τ=3: 20 | 706.1 s |

The fitted quality is already largely present with 8 particles. Gains from increasing particle count are small relative to the additional work. This is evidence about observed-play likelihood on this cohort, not competitive playing strength.

## Frozen native decision and cost screen

Each candidate was compared with 64 worlds on the same 20 M315 states. Updates used the normalized batched likelihood; SearchAgent ran the complete paired decision with the same seed and 12 candidates, 64 trials, and a 6,000 ms rollout cap. Order alternated by position. No errors or posterior fallbacks occurred.

| Worlds | Native update median / p90 / max (ms) | Median TV from 64-world posterior | Mean ESS (vs 64) | Root actions matching 64 | Gate |
|---:|---:|---:|---:|---:|---|
| 8 | 63.8 / 548.5 / 1,495.7 | 0.875 | 4.97 (34.72) | 15/20 | Fail: timing and agreement |
| 16 | 81.1 / 1,079.6 / 1,426.2 | 0.750 | 9.42 (34.72) | 16/20 | Fail: timing |
| 32 | 118.3 / 1,034.1 / 2,175.2 | 0.500 | 17.90 (34.72) | 16/20 | Fail: timing |

The preregistered limits were median ≤40 ms, p90 ≤100 ms, no fallback/parity errors, and at least 16/20 matching root actions. All budgets miss the p90 limit by a wide margin. The 8-world candidate also misses median and agreement; 16 and 32 meet the agreement floor but miss both timing limits. Therefore no reduced budget is a viable replacement for 64, despite positive predictive-fit evidence.

An explicitly post-hoc check found strong state dependence in the 8-world runtime: three states with at most seven occupied board squares had median 21.7 ms (p90 37.2), while the other 17 states had median 78.0 ms (p90 548.5). The slowest case was 1,495.7 ms with eight board tiles; the next slowest was 548.5 ms with 19 tiles. The sample is too small and phase-narrow to establish a complexity law, but it suggests legal-move branching and board shape dominate tail latency more than the nominal particle count alone. This does not alter the frozen all-state gate.

## Interpretation and next research question

The data do not falsify the observed-play likelihood model. They show that a low particle count approximates its held-out likelihood well but represents the posterior too sparsely to reproduce downstream decisions, while the native update has a heavy-tailed cost. This separates predictive fit from decision sufficiency and compute feasibility.

Do not repeat a direct 8/16/32 particle-count sweep on this reply cohort. A new hypothesis should reduce the cost of evaluating a proposed rack or preserve decision-relevant posterior mass without simply lowering particle count. A candidate direction is a common proposal pool with deterministic importance-weight refinement: draw a compact public-consistent rack pool once, cache each rack's legal-move softmax normalizer, then compare a cheap stratified/proposal-weight estimate against the existing 64-world posterior on fresh observed replies. First test estimator bias, decision stability, and tail latency on held-out states; require an independent live-reply cohort before any strength screen.

## Artifacts and reproduction

- Preregistration: [`M-324_low_cost_posterior_preregistration.md`](M-324_low_cost_posterior_preregistration.md)
- Fit artifacts: [`M-324_summary.json`](M-324_particle_ablation/M-324_summary.json), `M-324_worlds_{8,16,32}.json`
- Native artifacts: `M-324_native_gate.json`, `M-324_native_gate_worlds_{16,32}.json`, `M-324_native_gate_curve_summary.json`
- Scripts: `mitsake/scripts/m324_particle_budget_ablation.py`, `mitsake/scripts/m324_native_budget_gate.py`, `mitsake/scripts/m324_native_budget_curve.py`
- Fit command: `python mitsake/scripts/m324_particle_budget_ablation.py --turn-jsonl ai-vault-scrabble/AI_Vault/experiments/traces/M-310_live_collection_20266169.jsonl --output-dir ai-vault-scrabble/AI_Vault/experiments/M-324_particle_ablation`
- Native command: `python mitsake/scripts/m324_native_budget_curve.py --turn-jsonl ai-vault-scrabble/AI_Vault/experiments/traces/M-310_live_collection_20266169.jsonl --output-dir ai-vault-scrabble/AI_Vault/experiments/M-324_particle_ablation`
- Runtime: Rust-backed Python environment (`SCRABBLE_ENGINE=rust`); no strength seed consumed. Next fresh strength seed remains `20266249`.

Rung 13 remains blocked on the frozen EX-182 significant-win promotion court.
