# M-412 retrospective covariance replay

## Question and limits

M-412's paired knowledge-gradient (PKG) rule modeled challenger-minus-baseline means independently, although each comparison contains a shared baseline value. This replay measured the dependence visible in M-412's already-used holdout worlds. It is a post hoc descriptive diagnostic, not an independent experiment, policy comparison, strength result, or revision of M-412's primary outcome.

## Procedure and integrity

The replay reconstructed the exact 30 M-412 public roots and reused the same 128 holdout worlds/root and candidate evaluation seeds. Every regenerated candidate mean matched the archived M-412 value within 1e-8. All roots completed; maximum root runtime was 78.7s, summed root runtime 1,016.6s, below the 180s/root and 1,800s total caps. The replay retained defined/undefined statistic counts.

Two execution errors are preserved. The first launcher failed before evaluation because its import path omitted the repository root (zero evaluations). The first corrected pass completed root 0's 1,536 evaluations and verified its archived means, then stopped because Pearson correlation is undefined for a constant series. The error is retained in `M-412_covariance_replay_diagnostic_results.json.progress.jsonl`; the amended analysis explicitly counts and omits undefined pairs, and the complete replay was written to `M-412_covariance_replay_retry1_results.json` with a separate progress journal.

## Descriptive results

| Summary across 30 roots | Mean | Median | Range |
|---|---:|---:|---:|
| Mean pairwise correlation among the 11 challenger-minus-baseline series | +0.504 | +0.519 | +0.273 to +0.707 |
| Mean correlation of challenger value with baseline-candidate value | +0.534 | +0.530 | +0.306 to +0.816 |
| `Var(Vj−V0) / (Var(Vj)+Var(V0))`, averaged across challengers | 0.473 | 0.472 | 0.185 to 0.703 |

The average cross-challenger correlation was +0.520 early, +0.510 middle, and +0.481 late. The average variance ratio was 0.371 early, 0.506 middle, and 0.542 late. Thirty of 1,650 within-root challenger-pair correlations were undefined because a return series was constant; these were omitted and counted.

## Interpretation and next experiment

These results show substantial dependence in this fixed holdout cohort and lower variance from pairing each challenger value with the baseline on the same hidden-rack world. They make independent posterior means a plausible misspecification in M-412's KG query model. They do **not** show that this misspecification caused the adverse regret, that dependence should be represented as a prior over true move values, or that correlated KG would improve selection.

External method transfer: [Frazier, Powell & Dayanik (2009)](https://collaborate.princeton.edu/en/publications/the-knowledge-gradient-policy-for-correlated-normal-beliefs/) model a correlated multivariate-normal belief over alternative means and choose measurements by the KG value; their result concerns ranking and selection under that belief model. The replay here estimates dependence among noisy Scrabble returns, which is not itself a prior covariance over true move equities. Separately, [Carpentier & Locatelli (2016)](https://proceedings.mlr.press/v49/carpentier16.pdf) formulate fixed-budget best-arm identification in terms of probability of identifying an optimal arm and expected simple regret; this is an alternative objective-aligned family, not an algorithm tested by M-412.

The next falsifiable experiment should compare a correlated-belief allocator with paired sequential, using new development positions, equal candidate-world budgets, and independent holdout worlds. It must retain per-world vectors so covariance estimates and shrinkage choices can be audited. A fixed-budget best-arm method that directly targets simple regret is a structurally distinct alternative. The primary-source methods and their assumptions are recorded in the preregistration and session checkpoint.

## Reproduction

From `mitsake/`:

```powershell
.\.venv\Scripts\python.exe scripts\m412_covariance_replay_diagnostic.py `
  --trace ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-386_observation_20266819.jsonl `
  --audit ..\ai-vault-scrabble\AI_Vault\experiments\M-310_live_data_audit_20266819_M386.json `
  --primary ..\ai-vault-scrabble\AI_Vault\experiments\M-412_paired_knowledge_gradient_allocator_results.json `
  --output ..\ai-vault-scrabble\AI_Vault\experiments\M-412_covariance_replay_retry1_results.json
```

The output path exists; any future comparative evaluation needs a new preregistration, cohort, freeze, and output destination.
