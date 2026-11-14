# M-358: Independent adjusted exposure-association replication — results

## Disposition

**The association remains positive after the frozen adjustments on fresh data.** On the independent M-357 cohort (222 positions, 20 game clusters), the partial Spearman correlation between board exposure and next raw Macondo reply score was **0.228**; game-cluster bootstrap 95% CI **[0.073, 0.372]**. The registered secondary replication gate passes.

M-358 is a sensitivity analysis on fresh games, not a causal estimate or strength test. Its controls and analysis were carried over unchanged from M-356; no coefficients were fit to M-357.

## Measurements

- 222/222 exact joins, 20 game clusters, 10,000/10,000 finite bootstrap replicates.
- Adjusted exposure/reply partial Spearman: 0.228, 95% CI [0.073, 0.372].
- Adjusted static-equity comparator: 0.024.
- Total decision time at or above 6,000 ms: 127/222; maximum 18,157 ms. This is total decision elapsed time, not an inner rollout-cap flag.
- Raw exposure/reply Spearman below 6,000 ms: 0.364 (95 positions); at/above: 0.238 (127); high-minus-low: -0.126. Descriptive only.
- Runtime 35.6 seconds; no seeds or panels used.

## Research implication

Across M-352/M-355 and fresh M-357/M-358 cohorts, public-rack exposure consistently predicts next reply points, with the strongest unadjusted relationship when the bag is nearly empty. M-355's global Pareto gate still failed, and M-357's global dominated fraction was only 6.6%. This evidence supports further targeted mechanism research, not a general exposure penalty. The next experiment should preregister a low-bag counterfactual mechanism test, preserve the current champion, and explicitly account for EX-221's crushed wider exact-endgame threshold and existing exact solver activation.

## Reproduction

From `mitsake/`:

```powershell
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\m358_adjusted_exposure_replication.py --m357-json ..\ai-vault-scrabble\AI_Vault\experiments\M-357_fresh_exposure_replication.json --turn-jsonl ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-357_fresh_exposure_replication_20266299.jsonl --output-json ..\ai-vault-scrabble\AI_Vault\experiments\M-358_independent_adjusted_exposure_replication.json --bootstrap 10000
```

Full hashed output: [`M-358_independent_adjusted_exposure_replication.json`](M-358_independent_adjusted_exposure_replication.json). Preregistration: [`M-358 preregistration`](M-358_independent_adjusted_exposure_replication_preregistration.md).
