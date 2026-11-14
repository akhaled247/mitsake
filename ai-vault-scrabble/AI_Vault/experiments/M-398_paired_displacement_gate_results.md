# M-398 paired displacement gate ? development result

## Result

The frozen replay analyzed all 40 eligible roots from the M-396 public trace. Thirty-four completed; six reached the 120-second worker cap and were killed/reaped in under 0.05 seconds. There were zero integrity or implementation errors. No retries were made.

The paired-gate minus unconditional protected regret was **?1.405 points** (root-bootstrap 95% CI **[?3.662, +0.657]**), failing the preregistered signal rule (mean at most ?2 and upper endpoint below zero). The gate selected no challenger on any completed root. Unconditional protected selection chose a challenger on 52.9% of roots.

Mean holdout regret was 4.231 for narrow12, 8.252 for unconditional protected selection, and 6.847 for gated selection. Thus the gate improved the protected policy by 1.405 points, but gated selection remained 2.616 points worse than narrow12.

## Interpretation

This is reused-position move-regret evidence, not independent confirmation or playing strength. The strict six-world gate always retained the protected core incumbent; it did not validate challenger displacement. Its moderate improvement over unconditional final-mean choice was statistically inconclusive and missed the preregistered two-point target. The gated policy's remaining loss versus narrow12 indicates that finalist gating alone does not repair the protected schedule. In particular, the 12-core incumbent selected after four samples remains a plausible failure point, but M-398 did not identify candidate moves or isolate that causal mechanism.

The next experiment should not tune the six-world threshold on M-396. Use fresh public roots to test a materially different allocation that spends more of the fixed 96-call budget on finalists, retains the narrow12 paired-sequential control, and evaluates an incumbent/challenger pair on more shared worlds. Any positive move-regret result still needs competitive-strength confirmation on the frozen Macondo court.

## Reproduction and artifacts

Run from repository root:

```powershell
python mitsake/scripts/m398_reused_trace_analysis.py --trace ai-vault-scrabble/AI_Vault/experiments/traces/M-396_observation_20266940.jsonl --audit ai-vault-scrabble/AI_Vault/experiments/M-310_live_data_audit_20266940_M396.json --input-freeze ai-vault-scrabble/AI_Vault/experiments/M-398_analysis_input_freeze.json --output ai-vault-scrabble/AI_Vault/experiments/M-398_reused_trace_paired_gate_results.json
```

The output path already exists; the runner refuses overwrite. Analysis code/test freeze and source hashes are recorded in `M-398_analysis_input_freeze.json`; result/progress/root-summary hashes are recorded in `M-398_analysis_manifest.json`. The raw numerical result is `M-398_reused_trace_paired_gate_results.json`.
