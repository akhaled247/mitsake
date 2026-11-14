# M-357: Fresh candidate-board exposure replication — results

## Disposition

**The preregistered predictive association replicated on fresh games.** Across 222 eligible positions in 20 new M-357 games, selected-board mean opponent maximum score across public-uniform rack worlds correlated with the next Macondo raw placement score at Spearman **0.320** (game-cluster bootstrap 95% CI **[0.211, 0.423]**). The preregistered replication signal passes.

This is predictive association, not a causal move effect or strength improvement. M-357 held the baseline policy fixed, used the M-352/M-355 exposure descriptor without fitting, and did not log or inspect Macondo racks. No production changes or promotion use.

## Collection and integrity

- Seeds `20266299-20266318`; 20/20 games complete, zero truncations, serial total wall **5,319.3 s**.
- Trace: 465 rows, 230 Mitsake search decisions, 225 Macondo response plays; M310 integrity audit passed, all 230 unseen-multiset checks passed, zero privacy violations.
- Observation panel: 7 wins, 13 losses, mean spread -8.65 (95% CI [-44.65, +27.35]). This is a single-arm baseline observation and is not a treatment result.
- Exposure audit: 222/222 eligible positions, 20 games, zero errors, 404.9 s; exact first-12 native/Python candidate parity and all eight public rack worlds per nonterminal action. Two selected moves were outside the root top 12 and were retained as labeled comparison actions.
- Robustly dominated selected moves: 15/222; game-macro fraction 6.64% (95% CI [3.91%, 8.97%]), still below M-355's broad-cohort 10% gate.
- Selected static equity versus next raw reply points: Spearman 0.169.

## Frozen phase summaries

| Bag tiles | Positions | Exposure/reply Spearman |
| --- | ---: | ---: |
| 61+ | 62 | 0.165 |
| 31–60 | 70 | 0.007 |
| 15–30 | 34 | 0.076 |
| 0–14 | 56 | 0.767 |

Finer post-hoc split: bag 0 had 18 positions and Spearman 0.913; bag 1–14 had 38 and 0.659; bag 15+ had 166 and 0.094. These exploratory strata suggest the aggregate relationship is concentrated late, but the small strata and post-hoc split do not establish a distinct late-game causal mechanism.

## Interpretation

M-357 independently confirms that the public-rack best-score exposure descriptor predicts actual next raw reply points. The broad Pareto-dominance rate remains below 10%, so the original simple general-purpose exposure explanation is still rejected by its frozen gate. The repeated low-bag pattern is a new, narrower hypothesis seed. Any next algorithm should target that regime and must account for existing exact-endgame and maximum-score reply behavior; merely raising the exact solver threshold is prohibited by crushed EX-221 evidence.

M-358 applies M-356's fixed adjustment model to M-357 as a fresh-cohort secondary replication. Its result is in [`M-358 results`](M-358_independent_adjusted_exposure_replication_results.md).

## Reproduction

Integrity audit from `mitsake/`:

```powershell
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\m310_live_data_audit.py --panel-json ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\M-357_fresh_exposure_replication_20266299_20games.json --turn-jsonl ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-357_fresh_exposure_replication_20266299.jsonl --experiment-id M-357 --output-json ..\ai-vault-scrabble\AI_Vault\experiments\M-357_fresh_exposure_integrity.json
```

Exposure audit:

```powershell
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\m357_fresh_exposure_replication.py --turn-jsonl ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-357_fresh_exposure_replication_20266299.jsonl --output-json ..\ai-vault-scrabble\AI_Vault\experiments\M-357_fresh_exposure_replication.json --wall-cap-seconds 7200
```

Raw panel, trace, integrity summary, and complete position/world data are in the linked `bench-external/`, `traces/`, and [`M-357_fresh_exposure_replication.json`](M-357_fresh_exposure_replication.json) artifacts. Collection and analysis design: [`M-357 preregistration`](M-357_fresh_exposure_replication_preregistration.md).
