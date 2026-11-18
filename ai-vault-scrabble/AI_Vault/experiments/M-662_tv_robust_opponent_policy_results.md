# M662 results: total-variation robust opponent-policy choice

**Date:** 2026-11-15. **Status:** finite-support algorithm correctness gate passed; Scrabble transfer and strength untested.

## Frozen procedure and integrity

The final corrected pre-run freeze is `M-662_implementation_freeze_v3.json`. Its five preregistration, amendment, implementation, test, and oracle-runner hashes matched before rerun. The original attempt failed at module import before any LP call; a pre-execution audit also added hard-deadline enforcement. Both launch corrections and superseded freezes are preserved; no algorithm, radius, random corpus, oracle, or acceptance gate changed.

The frozen run evaluated 120 deterministic random payoff tables, six actions/table, 2-5 positive-prior models, five radii `{0, 0.10, 0.25, 0.50, 1}`, and 3,600 action/radius rows against an independent SciPy HiGHS linear-program oracle. It completed in **7.16s** under the 300s cap. Maximum absolute value error was **5.69e-14**, below the `1e-7` gate. All LP calls succeeded and the result JSON records the seed, counts, and worst numerical discrepancy. The focused opponent-model suite passed **15/15** tests, including nominal/full-worst-case endpoints, the M651 disagreement fixture, zero-prior support, monotonicity, tie behavior, and invalid inputs.

## Interpretation

This confirms the finite TV-ball inner minimizer and root-action scoring implementation against an independent LP formulation on the preregistered synthetic corpus. It supports the mechanism that bounded distributional robustness interpolates between nominal posterior expectation and full worst case. The fixed radius `0.10` remains uncalibrated for Scrabble; random payoff matrices are not a game distribution. No legal-state decision evidence, predictive benefit, general playing strength, default/champion change, or EX-182 evidence follows from this result.

## Disposition and next experiment

Retain `score_root_actions_tv_robust` as an isolated research helper; do not wire it into `SearchAgent`. Proceed to M663: fresh local legal NWL23 states, fixed reply-model support, independent training and held-out opponent-rack worlds, and a preregistered decision-value transfer gate. If the local state/value mechanism does not pass, do not collect a competitive strength panel. M660 remains blocked before execution and may resume only after a separately preregistered no-data handoff probe demonstrates allocation, remote execution, and artifact recovery.

## Reproduction

From `mitsake/`:

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_opponent_model_choice.py --tb=line --override-ini addopts= -q
.\.venv\Scripts\python.exe scripts/m662_tv_robust_oracle.py --output ..\ai-vault-scrabble\AI_Vault\experiments\M-662_tv_robust_oracle_results.json --timeout-seconds 300
```

The raw JSON SHA256 is `722df18eb057b72b2fc45cb0b2a1fe888bbe66895597fdbf7b17a780e646b176`. No Macondo game seeds or labels were read.
