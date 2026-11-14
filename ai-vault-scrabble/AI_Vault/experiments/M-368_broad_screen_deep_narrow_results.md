# M-368: broad depth-one screen, narrow deepening ? results

## Disposition

The frozen continuation gate **failed**. Full-list depth-one PEG screening followed by deepening eight candidates completed depth four in all nine eligible states and stayed well under the matched clock. On eight exact-evaluable pairs, however, mean treatment-minus-control regret was `+0.25` points (10,000 game-cluster bootstrap, seed `3680001`, 95% CI `[0.0, 0.75]`). Control regret was zero; treatment had one two-point error. The required improvement of at least two points and CI upper endpoint below zero were both missed. Do not tune this policy on the M-368 cohort. No strength claim or promotion follows.

## Collection and integrity

- Seeds `20266439-20266478`: 40 serial games against the unchanged M-357 `macondo-simming` baseline, completed without substitutions.
- M-310 passed all 40 games, 479/479 unseen-multiset checks, and zero privacy violations. It recorded 963 trace rows, including 484 Macondo rows.
- The observational panel had 13 wins, 27 losses, score rate `0.325`, and mean spread `-33.825` (95% t interval `[-63.63, -4.02]`). This is diagnostic context only, not a strength confirmation.
- Nine empty-bag states were eligible: four with seven combined rack tiles and five with eight. One exact root timed out at 60 seconds, leaving eight paired-evaluable positions.

## Frozen comparison and findings

Control used the top eight immediate-score legal plays plus the observed action. Treatment completed a depth-one iteration over all legal plays, kept the eight highest PEG values, and deepened those through depth four. Both used a shared transposition table and the same `min(candidate count ? 250 ms, 2,250 ms)` budget.

- Control and treatment both reached depth four in all nine eligible states. Treatment's p95 wall time was `782.1 ms`, 39.1% of the 2,000 ms matched budget.
- Among eight exact-evaluable roots, the static top-eight list contained an exact-best move in 7/8; the full legal list did in 8/8. This extra coverage did not become better selected moves.
- Seven-tile states (4 pairs): control mean regret `0`, treatment `0.5`, delta `+0.5`.
- Eight-tile states (4 pairs): both mean regrets `0`, delta `0`; the fifth eight-tile root timed out and is not included.
- The only positive treatment regret was two points on a seven-tile state with 53 legal moves. Treatment selected a move at immediate-score rank 29; control selected the exact-best move at rank 1. In another state treatment selected rank 22 but tied the control's exact value. These examples indicate that the depth-one PEG screen can promote a low immediate-score move without improving exact value.
- Across all nine states, each arm reached depth four. The treatment did not need its full budget, so the measured failure is a ranking/selection issue in this sample, not evidence that broad screening prevented deeper search.

The experiment falsifies the proposed causal claim for this cohort: full-list depth-one screening did not improve exact regret over the existing top-eight search. It does not establish that the underlying broader candidate coverage is useless; M-367/M-368 together show that coverage can increase while the selection rule remains unreliable.

## Deviations and limits

One exact root timed out at the preregistered 60-second cap and was excluded without replacement. The minimum of eight paired positions was met. The full observation cohort and frozen analysis completed within their respective caps. No threshold, seed, candidate order, or gate was changed after observing outcomes.

## Artifacts and reproduction

- Preregistration: [M-368 preregistration](M-368_broad_screen_deep_narrow_preregistration.md)
- Panel: `bench-external/M-368_broad_screen_observation_20266439_40games.json`
- Trace: `traces/M-368_broad_screen_observation_20266439.jsonl`
- Integrity: `M-368_live_integrity.json`
- Raw comparison: `M-368_broad_screen_deep_narrow.json`
- Analysis: `mitsake/scripts/m368_broad_screen_deep_narrow.py`
- Trace SHA-256: `ebed1bdd6341092ccc3832d5b1d173c3bd9713425f21e516a4185f7a9996ed55`
- Panel SHA-256: `f4d353e842b53e8b0844db8dabbc6b8406de15b058496606a392f12fef3cad57`
- Integrity SHA-256: `349cde4559308cdbf12f1910e6b192eb5ea175dd18e3bcb0a5ee334d7791370e
- Analysis SHA-256: `4c3edee94fd3500da2b4134814c437ae57bf79a976b7e1c9b4ccbab9f25cd7e8`

From `mitsake/`, run the frozen analysis with the project virtual environment used for this experiment:

```powershell
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\m368_broad_screen_deep_narrow.py --trace ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-368_broad_screen_observation_20266439.jsonl --panel ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\M-368_broad_screen_observation_20266439_40games.json --integrity ..\ai-vault-scrabble\AI_Vault\experiments\M-368_live_integrity.json --output ..\ai-vault-scrabble\AI_Vault\experiments\M-368_broad_screen_deep_narrow.json --wall-cap-seconds 7200
```
