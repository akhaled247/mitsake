# M-358: Independent adjusted exposure-association replication — preregistration

**Date:** 2026-11-07. **Type:** frozen secondary sensitivity on the fresh M-357 cohort. No additional data, strength test, or production change.

## Question

M-357 independently replicated a positive unadjusted association between selected-board exposure and the next Macondo raw score. M-356's adjustment specification was fixed before M-357 collection. Apply that same specification unchanged to the fresh M-357 positions to test whether the association persists after accounting for measured move difficulty.

## Frozen population and method

- Use all 222 positions in complete `M-357_fresh_exposure_replication.json`, joined to trace `M-357_fresh_exposure_replication_20266299.jsonl` by `(seed, game_index, turn_index)`.
- Require trace hash `007e5158d41034020cbb8c9341b80e0e6f226c46219c5d532e206aaee989085a`, 20 game clusters, and no missing joins.
- Recompute M-356's partial Spearman exactly: residualized pooled ranks of exposure and raw reply score, adjusted for ranked chosen static equity, bag count, `log1p(legal action count)`, `log1p(total decision elapsed ms)`, and the four frozen bag-phase indicators.
- Use 10,000 deterministic game-cluster bootstrap replicates, resampling `(seed, game_index)` groups and recomputing ranks and residualization each replicate.
- The secondary replication passes if the 95% interval lower endpoint exceeds zero. Also report the same adjusted static-equity comparator. No phase cut, coefficient, control, or threshold may be retuned.

This analysis is secondary/post-hoc relative to M-357's preregistered primary raw association; it is nevertheless on a fresh cohort independent of M-352/M-355/M-356. It remains predictive, not causal or strength evidence. A positive result can motivate a separate algorithm proposal but cannot by itself authorize implementation or promotion.

## Integrity and reproduction

Require 222/222 joins, 20 clusters, and 10,000 finite bootstrap estimates. No seeds or panels are used. Maximum runtime 20 minutes.

```powershell
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\m358_adjusted_exposure_replication.py --m357-json ..\ai-vault-scrabble\AI_Vault\experiments\M-357_fresh_exposure_replication.json --turn-jsonl ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-357_fresh_exposure_replication_20266299.jsonl --output-json ..\ai-vault-scrabble\AI_Vault\experiments\M-358_independent_adjusted_exposure_replication.json --bootstrap 10000
```
