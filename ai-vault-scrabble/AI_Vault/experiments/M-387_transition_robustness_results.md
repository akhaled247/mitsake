# M-387 ? evaluator-transition robustness results

## Disposition

**Legacy move-regret signal observed; diagnostic only.** The preregistered primary gate passed on 31 complete roots. This shows that the paired-racing regret signal exists under the `legacy` transition on these reused public positions. It is not a playing-strength result and does not reopen M-380's stopped online configuration.

## Completion and integrity

The fixed cohort contained 40 eligible public roots from the M-386 trace. Thirty-one completed both evaluator transitions; nine hit the frozen 240-second per-root cap and were retained as timeouts without retries or replacements. The frozen minimum was 30 complete roots and the maximum permitted exclusions was 10. Each completed root used 12 candidates, four methods at exactly 96 discovery evaluations per method/transition, and 256 shared holdout worlds per transition. The M-310 audit and frozen trace/audit hashes passed. M-386 panel outcomes and opponent hidden racks were not read or used.

## Primary result

Under `legacy`, paired sequential minus independent uniform mean holdout regret was **-3.847 points**, with root-bootstrap 95% CI **[-6.318, -1.633]** (10,000 resamples, seed `3870001`). The unchanged gate (mean ? ?2 and upper endpoint < 0) passed.

| Transition | Method | Mean regret | Median regret | Oracle matches | Mean time/root |
| --- | --- | ---: | ---: | ---: | ---: |
| `legacy` | independent_uniform | 5.079 | 1.863 | 10/31 (32.3%) | 1.769s |
| `legacy` | paired_uniform | 4.050 | 2.439 | 12/31 (38.7%) | 1.844s |
| `legacy` | independent_sequential | 3.415 | 0.842 | 14/31 (45.2%) | 1.790s |
| `legacy` | paired_sequential | 1.232 | 0.000 | 19/31 (61.3%) | 1.804s |
| `legal_state` | independent_uniform | 3.718 | 0.687 | 14/31 (45.2%) | 1.828s |
| `legal_state` | paired_uniform | 3.075 | 0.000 | 18/31 (58.1%) | 1.755s |
| `legal_state` | independent_sequential | 3.364 | 0.059 | 15/31 (48.4%) | 1.801s |
| `legal_state` | paired_sequential | 1.868 | 0.000 | 18/31 (58.1%) | 1.779s |

The descriptive paired-sequential minus independent-uniform contrast under `legal_state` was -1.851. The transition interaction (legacy contrast minus legal-state contrast) was -1.997, bootstrap 95% CI [-5.099, 0.782]. Because that interval crosses zero, the data do not establish that evaluator transition changes the allocator effect. The legacy signal is consistent with M-386's result but does not explain M-380's adverse online screen.

## Research interpretation

This is a fixed-budget best-arm identification problem: each legal move is an arm; a sampled rack/draw world is a noisy payoff; the action returned is judged by simple regret. Sequential halving is a known fixed-budget method, and common-world pairing is a variance-reduction adaptation tested here rather than a new theoretical result. Fixed-budget best-arm identification literature evaluates the selected arm by simple regret and studies phased elimination (for example, [Karnin, Koren & Somekh, NeurIPS 2013](https://papers.neurips.cc/paper/4640-best-arm-identification-a-unified-approach-to-fixed-budget-and-fixed-confidence.pdf)). Its guarantees do not automatically transfer to correlated paired rewards or to online game strength.

The next diagnostic should test a different limitation: whether the 12-move candidate set captures strong moves before the allocator spends its budget. A low regret conditional on a truncated candidate set cannot detect omitted good moves. Keep M-380's online configuration stopped, retain the champion/default/EX-182 gate, and do not reuse these states as independent confirmation.

## Reproduction and artifacts

From `mitsake/`, with the frozen release extension on `PYTHONPATH`:

```powershell
$env:PYTHONPATH = 'C:\Users\abdul\AppData\Local\Temp\mitsake-m383-wheel'
python scripts/m387_transition_robustness.py --trace ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-386_observation_20266819.jsonl --audit ..\ai-vault-scrabble\AI_Vault\experiments\M-310_live_data_audit_20266819_M386.json --output ..\ai-vault-scrabble\AI_Vault\experiments\M-387_transition_robustness_results.json
```

Raw root results, timeout/progress journal, frozen protocol, and preregistration are preserved beside this report. `M-387_transition_robustness_analysis.json` records checks and artifact hashes. No seeds were used. Champion, production defaults, and EX-182 are unchanged.
