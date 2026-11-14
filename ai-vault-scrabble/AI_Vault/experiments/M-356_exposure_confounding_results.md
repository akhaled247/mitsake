# M-356: Candidate-board exposure confounding sensitivity — results

## Disposition

**Conditional predictive signal survives the measured adjustments.** The partial Spearman correlation between selected-board opponent best-score exposure and the next Macondo raw placement score was 0.322 after adjusting ranked scores for selected static equity, bag size, legal-action count, total decision elapsed time, and bag-phase indicators. The 20-game-cluster bootstrap 95% interval was [0.143, 0.474], so the preregistered lower-bound gate passed.

This remains a post-hoc result on the same 219 M-352 positions used by M-353 and M-355. It is not independent validation, causal evidence, or a strength result. It does not authorize a strategy change. It does justify one fresh-cohort replication of the fixed predictive association.

## Measurements

- 219/219 exact position joins, 20 game clusters, finite results, 10,000/10,000 bootstrap replicates.
- Adjusted exposure/reply partial Spearman: **0.322**, game-cluster bootstrap 95% CI **[0.143, 0.474]**.
- Adjusted static-equity/reply comparator (adjusting for exposure and the same context): **0.087**.
- Exposure/reply raw Spearman below 6,000 ms total decision elapsed time: 0.361 (112 positions); at or above 6,000 ms: 0.315 (107 positions); difference high-minus-low: -0.046.
- Maximum total decision elapsed time: 21,658.921 ms. The M-352 6,000 ms option caps rollout work; it does not guarantee the whole decision finishes within 6,000 ms.
- Analysis runtime: 33.4 seconds; no seeds or matches used.

The elapsed-time strata do not show that cap-near choices caused the exposure association; the group split is descriptive and the boundary is not a verified rollout-cap-hit flag.

## Next

M-357 independently replicates the frozen exposure/reply association on a new 20-game baseline observation cohort. No move policy, search setting, score criterion, or threshold will change. A replicated association supports further mechanism work only; a strategy change still requires its own preregistration and matched-compute strength evaluation, and EX-182 promotion remains separate.

## Reproduction

From `mitsake/`:

```powershell
..\ai-vault-scrabble\.venv\Scripts\python.exe -m py_compile scripts\m356_exposure_confounding_audit.py
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\m356_exposure_confounding_audit.py --m355-json ..\ai-vault-scrabble\AI_Vault\experiments\M-355_candidate_board_exposure.json --turn-jsonl ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-352_live_collection_replacement_20266279.jsonl --output-json ..\ai-vault-scrabble\AI_Vault\experiments\M-356_exposure_confounding.json --bootstrap 10000
```

Full configuration, exclusions, hashes, and bootstrap results are in [`M-356_exposure_confounding.json`](M-356_exposure_confounding.json); preregistration: [`M-356_exposure_confounding_preregistration.md`](M-356_exposure_confounding_preregistration.md).
