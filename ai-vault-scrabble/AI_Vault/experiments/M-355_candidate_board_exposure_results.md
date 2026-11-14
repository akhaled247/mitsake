# M-355: Candidate-board opponent exposure audit — results

## Disposition

**No strategy follow-up signal under the frozen conjunctive gate.** The sampled public-rack exposure diagnostic robustly dominated the selected move in 14/219 positions; the game-macro estimate was 6.5% (game-cluster bootstrap 95% CI 3.9%–8.6%), below the preregistered 10% threshold. The correlation gate passed: selected-move mean opponent best-score exposure correlated with the actual next Macondo raw placement score at Spearman 0.372 (game-cluster bootstrap 95% CI 0.203–0.520). Because both conditions were required, the preregistered diagnostic follow-up signal is **false**. Do not implement an exposure penalty from these data.

This is descriptive evidence only. The cohort was already used in M-353; it is not independent confirmation and does not support a causal or playing-strength claim. No production defaults or champion state changed.

## Execution and integrity

- Frozen cohort: M-352 replacement trace, seeds `20266279–20266298`.
- Eligible: 219 search-seat plays followed by a Macondo play; 221 candidate transitions were seen, with two following non-play actions and four turns without a following row excluded by the eligibility rule.
- Evaluated: 219/219 across 20 games; zero errors; no two-hour cap hit; 373.6 seconds.
- Per position: exact ordered parity for the first 12 native and Python `equity_score_union` actions; eight deterministic public-consistent racks shared across each position's candidate boards; selected action and observed response placements validated.
- Root coverage: 217/219 selected actions were in the top 12. The two misses were retained as labeled thirteenth comparison actions, without concealing the coverage gaps.
- Legal action count: median 400, range 26–7,013.
- Terminal response scoring: use raw placement score as the response outcome and preserve settled score delta separately. This avoids treating terminal rack adjustment as raw move points.
- The raw file contains no Macondo rack observations. Public rack worlds were sampled without conditioning on the later played tiles.

## Measurements

| Measure | Result |
| --- | ---: |
| Robustly dominated selected moves | 14/219; game-macro 6.5% [3.9%, 8.6%] |
| Spearman: selected mean opponent best-score exposure vs next raw reply points | 0.372 [0.203, 0.520] |
| Spearman: selected static equity vs next raw reply points | 0.117 |
| Diagnostic follow-up gate | **False** (dominance threshold not met) |

By bag phase, exposure/reply-score Spearman was 0.025 (61+ tiles, 57 positions), 0.307 (31–60, 72), 0.326 (15–30, 33), and 0.559 (0–14, 57). These are unadjusted exploratory strata; they do not show that changing the move changes the reply score.

## Interpretation and next experiment

The maximum-score exposure descriptor tracked observed Macondo reply points in this reused cohort better than the chosen move's static equity did, but most selected moves were not robustly dominated under the eight public rack worlds. This weakens the claim that a simple immediate-equity/exposure Pareto error is a broad cause of losses. The positive association may reflect board/phase difficulty, a ceiling-vs-policy gap, or other confounding.

M-356 is preregistered as a same-cohort **sensitivity audit**: test whether the M-355 exposure association remains after accounting for game phase, legal-action count, and the observed Mitsake decision time, and report results separately by total decision time below/above 6,000 ms. The M-352 trace has 108/225 search plays at or above 6,000 ms and a 21,659 ms maximum total decision time; the configured cap bounds rollout work, not necessarily full decision time. This follow-up is post-hoc and descriptive, uses no new strength seeds, and cannot authorize a strategy change. If the association is explained by opportunity complexity or time stratum, move on to a separately sourced hypothesis rather than tuning the exposure statistic.

## Reproduction

From `mitsake/`:

```powershell
..\ai-vault-scrabble\.venv\Scripts\python.exe -m py_compile scripts\m355_candidate_board_exposure.py
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\m355_candidate_board_exposure.py --turn-jsonl ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-352_live_collection_replacement_20266279.jsonl --output-json ..\ai-vault-scrabble\AI_Vault\experiments\M-355_candidate_board_exposure.json --wall-cap-seconds 7200
```

Full position/world data, trace and script hashes, exclusions, phase summaries, and bootstrap outputs are in [`M-355_candidate_board_exposure.json`](M-355_candidate_board_exposure.json). Preregistration and its mechanical amendments are in [`M-355_candidate_board_exposure_preregistration.md`](M-355_candidate_board_exposure_preregistration.md).

## External mechanism provenance

Richards and Amir discuss avoiding opponent scoring opportunities and bingo-enabling boards in [“Opponent Modeling in Scrabble” (IJCAI 2007)](https://ijcai.org/proceedings/2007/239). M-355 tested a small board-exposure descriptor motivated by that strategic mechanism; it did not copy source code or validate the paper's algorithm on Mitsake/Macondo.
