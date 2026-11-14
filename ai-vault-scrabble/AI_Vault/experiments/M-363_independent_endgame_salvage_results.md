# M-363: independent endgame iteration-salvage diagnostic — results

## Disposition

The independent cohort does **not** meet the preregistered incremental decision-quality gate for last-completed-iteration salvage over depth-3-only PEG1. On nine paired exact-evaluable positions, mean treatment-minus-control regret was 0.0 points; the game-cluster bootstrap 95% interval was [0.0, 0.0]. The gate required at least a 2-point reduction and an interval upper endpoint below zero. Both requirements failed.

The availability mechanism did replicate: salvage returned values for 81/81 candidate actions (100.0%) across the ten positions with exact roots, versus 66/81 (81.5%) for depth-3-only control. That extra coverage did not improve the selected move on any of the nine positions where both arms could select. In one additional position the control returned no usable candidate values while salvage selected a zero-regret move; that position is not part of the paired primary outcome.

Both PEG1 variants were much better than immediate-score selection in this diagnostic. Mean selected regret was 0.1 for salvage across ten exact-root positions, 0.11 for control across its nine selectable positions, and 7.0 for immediate-score ranking across ten positions. The exact-best move was naturally present in the top-eight candidate set in 9/10 positions. These results support PEG1 continuation as a useful endgame diagnostic signal, but do not establish a general playing-strength gain or a distinct benefit from preserving earlier completed iterations.

## Frozen cohort and integrity

- 40 fresh observation games on seeds `20266319-20266358`; no strength panel was run.
- M-310 audit passed for all 40 games, 485 search turns, all 485 unseen-multiset checks, and zero privacy violations.
- Eleven eligible empty-bag positions were found: three with seven combined rack tiles and eight with eight. All were retained.
- Ten exact roots completed. One root timed out at the preregistered 60-second limit and remains unevaluable; no substitute was used.
- Nine positions had exact selected-action values for both PEG1 arms. The paired set spans nine distinct games.
- Every completed root value was at least each forced-action value. Candidate identities were checked against generated legal plays; observed move identity and score were checked against the trace.
- The treatment completion rate was 100% (81/81); control was 81.5% (66/81). The one root-timeout position was not run through either action evaluator.

## Per-position paired result

For paired rows, `regret = exact root value - forced-action value`.

| Seed / game / turn | Tiles | Control regret | Salvage regret | Score regret | Natural exact-best in top 8 |
|---|---:|---:|---:|---:|---|
| 20266323 / 4 / 24 | 7 | 0 | 0 | 20 | yes |
| 20266335 / 16 / 24 | 7 | 0 | 0 | 0 | yes |
| 20266337 / 18 / 26 | 8 | 0 | 0 | 26 | yes |
| 20266338 / 19 / 19 | 8 | 0 | 0 | 0 | yes |
| 20266345 / 26 / 26 | 8 | 0 | 0 | 0 | yes |
| 20266348 / 29 / 23 | 8 | 1 | 1 | 16 | no |
| 20266353 / 34 / 20 | 7 | 0 | 0 | 0 | yes |
| 20266354 / 35 / 25 | 8 | 0 | 0 | 0 | yes |
| 20266355 / 36 / 20 | 8 | 0 | 0 | 1 | yes |

The tenth exact-root position (seed `20266325`, game 6, turn 22; eight tiles) had no control selection because none of its eight candidate actions completed depth 3. Salvage completed values for all eight and selected a zero-regret action; immediate-score regret was 7. The eleventh eligible position (seed `20266344`, game 25, turn 23) hit the exact-root timeout.

## Interpretation and next research question

M-362's reused development set overstated the decision-quality implication of salvage: the independent cohort confirms recovery of usable values, but finds no move-quality difference wherever the control was already able to choose. The narrow benefit is fallback availability when the depth-3 arm cannot finish any candidate. Repeating the same salvage comparison unchanged is not justified.

The stronger signal is the gap between bounded continuation and raw-score ranking, alongside 9/10 natural top-eight coverage. The next experiment should test whether a compute-aware shared-budget endgame decision procedure improves choices over the current PEG1 control, especially when per-action iteration completion is uneven. It should allocate a fixed root budget across candidates and retain a safe immediate-score fallback, then compare against the current independent exact-oracle positions or a newly frozen cohort before any full-game trial. Keep the exact threshold, production routing, champion, and EX-182 court unchanged until a separate preregistered strength test clears its gates.

## Artifacts and reproduction

- Preregistration: [`M-363_independent_endgame_salvage_confirmation_preregistration.md`](M-363_independent_endgame_salvage_confirmation_preregistration.md)
- Raw outcomes: [`M-363_independent_endgame_salvage.json`](M-363_independent_endgame_salvage.json)
- Privacy audit: [`M-363_live_integrity.json`](M-363_live_integrity.json)
- Panel: [`bench-external/M-363_endgame_salvage_observation_20266319_40games.json`](bench-external/M-363_endgame_salvage_observation_20266319_40games.json)
- Trace: [`traces/M-363_endgame_salvage_observation_20266319.jsonl`](traces/M-363_endgame_salvage_observation_20266319.jsonl)
- Evaluator: `mitsake/scripts/m363_independent_endgame_salvage.py`
- Frozen trace SHA-256: `79f3639eb78eacb648f5c137f966b8a49e4c5db4d131a13941e6eb1a22d2fb1f`
- Frozen panel SHA-256: `4d0be46cd68f2acd3d6357f3be0ff9815f520c8e80c24a6d9626ea8472a49b95`
- Frozen integrity SHA-256: `6a71101c8702e3c20f3115f3549f135393e18b07810deae238235733733e2557`
- Evaluator SHA-256: `2a48bcdb6c371bae5c5710c69b14cc96adea515dceda28a4a92aeaf1ea1dd534`

From `mitsake/`, using the connected research environment:

```powershell
..\.venv\Scripts\python.exe scripts\m363_independent_endgame_salvage.py --trace ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-363_endgame_salvage_observation_20266319.jsonl --panel ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\M-363_endgame_salvage_observation_20266319_40games.json --integrity ..\ai-vault-scrabble\AI_Vault\experiments\M-363_live_integrity.json --output ..\ai-vault-scrabble\AI_Vault\experiments\M-363_independent_endgame_salvage.json --wall-cap-seconds 7200
```

The run completed in 294.5 seconds with 29 exact calls. This is an offline algorithm diagnostic, not a strength result. No candidate was promoted and no defaults changed.
