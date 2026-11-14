# M-385 — low-budget paired racing results

## Disposition

**Exploratory signal gate passed on reused development positions.** This supports further testing of paired sequential selection at a 96-call budget; it is not independent position confirmation, game-strength evidence, or grounds for production promotion.

## Frozen design and completion

The preregistered four methods each received exactly 96 candidate-world evaluations on the same 12 legal candidates. Sequential halving used the frozen `(12, 6, 3, 2)` active-candidate schedule and `(2, 4, 8, 12)` rounds. Each root's candidates were assessed on 256 new shared holdout worlds, separate from its discovery streams.

The selected cohort contained 40 public M-377 roots. Thirty-nine completed and one (root index 19, game seed `20266697`) exceeded the frozen 240-second root cap. It was excluded across all methods, not retried or replaced. The run exited successfully with 39 complete roots, above the 30-root minimum. All four methods had exactly 96 calls on every completed root; there were 12 candidates/root and unique root identifiers. Aggregate recorded root analysis time was 2,800.3 seconds, below the 3-hour total cap.

## Primary result

Paired sequential minus independent uniform mean holdout regret was **−3.249 points**, with the preregistered root-bootstrap 95% interval **[−4.917, −1.713]** (10,000 resamples, seed `3850001`). This met the frozen signal rule (mean at most −2 points and upper interval below zero).

| Method | Mean regret | Median regret | Oracle matches | Mean elapsed/root |
| --- | ---: | ---: | ---: | ---: |
| Independent uniform | 5.026 | 4.430 | 10/39 (25.6%) | 1.993 s |
| Paired uniform | 2.903 | 0.000 | 20/39 (51.3%) | 1.971 s |
| Independent sequential | 2.186 | 1.495 | 15/39 (38.5%) | 2.026 s |
| Paired sequential | 1.776 | 0.000 | 24/39 (61.5%) | 1.982 s |

All four methods used equal call budgets and had similar elapsed time in this sample. Secondary arm contrasts are descriptive; the registered inferential gate applies only to paired sequential versus independent uniform.

## Interpretation and limits

This result is consistent with the causal account that common-world pairing reduces noise in candidate comparisons, while sequential allocation spends later evaluations on surviving candidates. The four-arm pattern is suggestive: paired uniform substantially improved over independent uniform, and paired sequential had the lowest observed regret. M-385 does not establish which component generalizes, because roots were reused from M-377/M-384, the holdout oracle is the best of only 12 candidates under a finite 256-world estimate, and the diagnostic evaluator is fixed depth-2.

The result is not a match win-rate estimate and says nothing about exploitation by Macondo or other opponents. No game outcomes or hidden racks were analyzed. The signal calls for a preregistered test on genuinely fresh public positions; do not promote or change defaults from M-385.

## Reproduction and artifacts

Run from `mitsake` with the frozen extension available on `PYTHONPATH`:

```powershell
python scripts/m385_low_budget_paired_racing.py `
  --trace ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-377_paired_sequential_observation_20266679.jsonl `
  --audit ..\ai-vault-scrabble\AI_Vault\experiments\M-310_live_data_audit_20266679_M377.json `
  --output ..\ai-vault-scrabble\AI_Vault\experiments\M-385_low_budget_paired_racing_results.json
```

The full root-level raw results are in `M-385_low_budget_paired_racing_results.json`; the flushed progress journal, including the capped root, is adjacent as `.progress.jsonl`. Summary checks and artifact digests are in `M-385_low_budget_paired_racing_analysis.json`. The implementation/protocol/input freeze and preregistration remain unchanged.
