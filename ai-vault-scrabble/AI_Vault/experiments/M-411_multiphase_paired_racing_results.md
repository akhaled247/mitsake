# M-411 results — multi-phase paired-racing interaction

## Disposition

The preregistered phase-interaction gate **failed**. Across ten paired games and 30 distinct public positions, the registered late-minus-early interaction was +1.736 regret points; the descriptive paired-game bootstrap 95% interval was [-0.146,+3.720]. The prediction required a mean <= -2 with upper endpoint below zero. No phase-conditioned policy or strength claim follows.

Each root used exactly 96 discovery evaluations for independent uniform, paired uniform, and paired sequential, followed by 128 independent shared holdout worlds. All 30 roots completed within their 180-second root caps; all methods had exact budgets. No replacements were used.

| Bag phase | Roots | Independent uniform mean regret | Paired uniform | Paired sequential | Sequential − independent |
|---|---:|---:|---:|---:|---:|
| Early (46+) | 10 | 3.846 | 2.188 | 2.013 | -1.832 |
| Middle (21–45) | 10 | 3.879 | 3.946 | 2.577 | -1.302 |
| Late (1–10) | 10 | 1.379 | 2.691 | 1.283 | -0.097 |

The paired-game interaction values (late selector contrast minus early selector contrast) were `[5.770,-1.419,1.012,-0.374,-2.384,0.000,-0.687,6.523,6.028,2.889]`. Their mean is +1.736 and the registered descriptive bootstrap interval crosses zero. Paired sequential was descriptively better than independent uniform in early and middle positions, but nearly tied in the new late band. Paired uniform also improved over independent uniform early, but not in middle or late.

## Interpretation and limits

The evidence does not support a monotonic phase story. M-386’s prior result used bag-11–20 roots; M-411’s disjoint late band at bag 1–10 does not reproduce that gain, while early and middle M-411 strata show modest descriptive gains. These are reused M-386 observation games, not independent confirmation, and only ten games contribute to each phase. The independent holdout evaluator is a fixed diagnostic, not game strength.

M-380 and M-407 no-go results remain unchanged. No champion/default/EX-182 changes. Do not use these results to tune a bag cutoff. A phase-dependent allocator would need an independent public-position replication and then a separately preregistered elapsed-compute-matched online screen.

## Reproduction

From `mitsake/`:

```powershell
.\.venv\Scripts\python.exe scripts\m411_multiphase_paired_racing_interaction.py `
  --trace ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-386_observation_20266819.jsonl `
  --audit ..\ai-vault-scrabble\AI_Vault\experiments\M-310_live_data_audit_20266819_M386.json `
  --output ..\ai-vault-scrabble\AI_Vault\experiments\M-411_multiphase_paired_racing_results.json
```

Preregistration, source freeze, raw JSON/progress journal, runner, and analysis manifest are archived beside this report. Candidate placements were not persisted.
