# M-356: Candidate-board exposure confounding sensitivity — preregistration

**Date:** 2026-11-07. **Type:** post-hoc sensitivity analysis on the already-used M-352/M-355 cohort. No new games, strength claim, production change, or promotion use.

## Question and hypothesis

M-355 found an unadjusted association between selected-board opponent best-score exposure and the following Macondo raw score (Spearman 0.372), while robust domination was only 6.5% and failed the registered 10% gate. This follow-up asks whether the association remains after accounting for observable opportunity and decision difficulty.

**H1:** Exposure contains a distinct predictive signal for next raw reply points after conditioning on Mitsake static equity, bag size, the number of legal own moves, and total Mitsake decision time.

**H0 / falsification:** The exposure association is explained by those measured factors; the conditional rank association's game-cluster interval includes zero or is negative.

The test cannot establish causation or strength: the same games were already used for M-353 and M-355, the rack scenarios are public-uniform samples, and actual Macondo policy is not modeled by a best-score ceiling.

## Frozen inputs and population

- M-355 full result JSON and its exact M-352 trace: `M-355_candidate_board_exposure.json` and `traces/M-352_live_collection_replacement_20266279.jsonl`.
- Require trace hash `4b9aee48b27f631e9f9f839a754b5fdf3096ec47714d7a8a1233549d6962dc2f`, 219 matching eligible positions, and 20 game clusters. Do not add or drop positions based on values.
- Join each position by `(seed, game_index, turn_index)` to the Mitsake trace row. Exposure and selected static equity come from M-355; legal-action count is independently regenerated as in M-355; total decision elapsed time comes from trace telemetry.
- Total decision time `>= 6000 ms` is only a descriptive stratum boundary matching the configured rollout-cap magnitude. It is not asserted to be an inner-cap hit; full decision telemetry includes work outside the rollout cap.

## Frozen analysis

1. Primary statistic: partial Spearman association between selected mean opponent best-score exposure and next raw Macondo placement score. Compute it as the Pearson correlation between residualized pooled ranks of those two variables after linear adjustment for ranked chosen static equity, ranked bag count, ranked `log1p(legal_action_count)`, ranked `log1p(decision_elapsed_ms)`, and fixed indicators for the four M-355 bag-phase bins. Refit ranks and residualization for each bootstrap sample.
2. Uncertainty: 10,000 deterministic game-cluster bootstrap replicates, resampling the 20 `(seed, game_index)` clusters with replacement. Report percentile 95% CI. Do not tune the model or controls.
3. Secondary frozen descriptions: raw exposure/reply Spearman and sample counts separately for total decision elapsed time `<6000 ms` and `>=6000 ms`; also report their difference without a significance gate.
4. Report the analogous adjusted association for static equity as a descriptive comparator, with no model selection based on the comparator.

The sensitivity receives a **follow-up signal** only if the adjusted exposure 95% CI lower endpoint is above zero. Otherwise this measured-confounding explanation is sufficient for routing purposes and the public best-score exposure feature is closed for this cohort. No strategy intervention follows from either outcome; any future strength test requires independent data and a new preregistration.

## Integrity, resources, reproduction

Require all 219 exact joins, 20 clusters, finite statistics, and 10,000 completed bootstrap replicates. A failure makes the analysis incomplete; no partial inference. No tests or panels run. Runtime cap: 20 minutes. No seeds are allocated or spent.

```powershell
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\m356_exposure_confounding_audit.py --m355-json ..\ai-vault-scrabble\AI_Vault\experiments\M-355_candidate_board_exposure.json --turn-jsonl ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-352_live_collection_replacement_20266279.jsonl --output-json ..\ai-vault-scrabble\AI_Vault\experiments\M-356_exposure_confounding.json --bootstrap 10000
```
