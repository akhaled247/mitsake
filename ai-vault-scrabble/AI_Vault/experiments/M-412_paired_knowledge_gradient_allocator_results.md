# M-412 paired knowledge-gradient allocator

## Registered question

Does allocating paired candidate evaluations by approximate expected terminal decision value reduce independent-holdout move regret compared with the fixed paired-sequential schedule, at the same 96 candidate-world evaluations?

The source mechanism was the knowledge-gradient policy for sequential information collection. The original results assume normal populations and known common variance; those assumptions do not hold exactly for rack-conditioned Scrabble values. M-412 used a flat-normal approximation as a query heuristic only and made no confidence or optimality claim. No external source code was copied. Source references and transfer limits are in the preregistration.

A separate post hoc replay found positive cross-challenger dependence in the fixed holdout returns; see [`M-412 covariance replay`](M-412_covariance_replay_diagnostic_results.md). This descriptive result does not change the registered outcome or imply a causal explanation.

## Frozen procedure and validation

- Reused the exact 30 M-411 public roots: ten games, one early, middle, and late root per game; 12 candidates per root.
- Compared independent uniform, paired uniform, paired sequential, and paired knowledge-gradient (PKG), with exactly 96 discovery evaluations per method/root.
- Scored each choice on the same 128 independent holdout worlds/root. Holdout streams were disjoint from all four discovery streams.
- PKG used two shared initial rack worlds (24 evaluations), then 36 adaptive paired comparisons (72 evaluations), for exactly 96. Its candidate allocation total was 36 adaptive queries and 38 distinct paired worlds.
- All 30 roots completed; each phase had ten roots. Exact budgets, distinct/disjoint streams, finite results, and all root timing limits passed. Maximum root runtime was 85.99s; summed root runtime was 1,155.5s. The full run stayed below the 1,800s cap.
- Implementation and input hashes are recorded in `M-412_implementation_freeze.json`; complete root rows and flushed progress are in the JSON artifacts.

## Results

Primary contrast is PKG minus paired-sequential holdout regret (negative favors PKG): **+1.456 points**, game-cluster bootstrap 95% interval **[+0.279, +2.645]**. The preregistered gate (mean <= -1 point and upper endpoint < 0) failed in the adverse direction. PKG had lower regret on 8 roots, equal regret on 12, and higher regret on 10.

| Phase | Paired sequential mean regret | PKG mean regret | PKG minus paired sequential |
|---|---:|---:|---:|
| Early | 2.937 | 3.771 | +0.834 |
| Middle | 1.569 | 3.971 | +2.402 |
| Late | 0.988 | 2.122 | +1.133 |

The fixed paired-sequential method had lower average regret than PKG in each of the three reused phase cohorts. The pooled result does not support this PKG configuration or a fresh-position replication of it.

Descriptive allocation audit (not a registered endpoint): the empirical variance floor never engaged (pooled variance range 28.1–2,424.8 points²). PKG assigned an average of 8.37/36 adaptive paired queries to the first challenger; mean per-root allocation HHI was 0.233, compared with 0.083 for uniform allocation. This indicates concentrated allocation, but does not show that concentration caused the regret increase. The full per-root allocation vectors are in the raw JSON.

## Interpretation and disposition

Reject this particular pooled-variance, flat-normal expected-terminal-maximum allocation rule. Do not tune it on these roots or advance it to a competitive screen. This result does not falsify all adaptive allocation: the normal approximation, common-variance pooling, baseline-relative parameterization, and one-step value-of-information objective remain possible failure points. The current measurement cannot distinguish a poor query model from the general failure of uncertainty-directed allocation.

Next research direction: investigate whether the adverse result arose from model misspecification (including ignored covariance between candidate-minus-baseline estimates), winner's-curse concentration after only two initial worlds, or the broader value-of-information objective. Then test a structurally different best-arm identification rule that directly targets probability of correct selection or simple regret on a new cohort. Do not tune parameters on M-411/M-412 roots. Keep M-380/M-407 no-go outcomes, champion/default, and EX-182 unchanged. This is move-identification evidence on reused roots, not playing-strength evidence.

## Reproduction

From `mitsake/`:

```powershell
.\.venv\Scripts\python.exe scripts\m412_paired_knowledge_gradient_allocator.py `
  --trace ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-386_observation_20266819.jsonl `
  --audit ..\ai-vault-scrabble\AI_Vault\experiments\M-310_live_data_audit_20266819_M386.json `
  --output ..\ai-vault-scrabble\AI_Vault\experiments\M-412_paired_knowledge_gradient_allocator_results.json
```

The frozen output path already exists; reproduction requires a new output path and a separate preregistration/freeze before further measured work.
