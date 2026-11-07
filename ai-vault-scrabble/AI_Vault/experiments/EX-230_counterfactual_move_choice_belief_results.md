# EX-230 results: counterfactual move-choice rack filter

## Disposition

**Crushed screen; reject the mechanism for champion and do not run a confirm.** The preregistered five-game screen mean was **−43.2 points** (95% CI **−103.3 to +16.9**), with score rate **0.40** (2–3). The mean is at or below the preregistered −40 crushed threshold. No rung advancement.

Seed blocks 20264131–20264135 and 20264151–20264155 were fully run and are consumed.

## Court and intervention

The EX-182 lead court was held fixed: Rust, depth 2, 1200 ms cap, 12 candidates, 8 trials, `equity_score_union`, spread objective, legacy transition, exact endgame threshold 6, uniform allocator, and score-sacrifice guard enabled. The sole intervention was `search_opponent_rack_model=counterfactual_choice_filter`.

For each feasible old-rack particle, the existing Rust static-equity top-three generator retained the rack when the observed action was top three or its score was within 15 points of the top-ranked play. Fewer than 16 surviving particles caused the uniform supported-transition fallback.

## Panel result

| Seed | Search spread | Search score | Macondo score | Win |
|---:|---:|---:|---:|:---:|
| 20264131 | −80 | 378 | 458 | No |
| 20264132 | −147 | 336 | 483 | No |
| 20264133 | +5 | 430 | 425 | Yes |
| 20264134 | +9 | 356 | 347 | Yes |
| 20264135 | −3 | 426 | 429 | No |

- Mean spread: **−43.2**; standard error: 30.65; 95% CI: **[−103.28, +16.88]**.
- Score rate: **0.40**; 95% Wald interval: [−0.080, 0.880].
- Total wall time: 658.61 s; mean game wall time: 131.72 s.
- Depth-2 cap-hit fraction: **0.377** (23/61 decisions).
- Posterior updates: 55; sampled particles: 14,080; choice-filter survivors: 12,166 (86.3%); fallback decisions: 6; mean ESS per updated decision: 168.8; posterior sampling time: 220.90 s.

The support predicate was too permissive to materially concentrate the belief: most particles survived and ESS stayed high. The fallback rate was 10.9% of updates. The posterior update cost averaged 4.02 seconds per updated decision, putting substantial work outside the depth-2 cap and bringing total mean search time to 4.62 seconds per decision.

## Guardrail

On macondo-hasty-cgp seeds 20264151–20264155, the five-game guardrail scored 4–1 with mean spread **+77.4** (95% CI **−12.8 to +167.6**) and score rate **0.80**. It did not trigger the non-collapse guardrail. Depth-2 cap-hit fraction was 0.127; 58 posterior updates retained 12,434/14,848 sampled particles (83.7%), with 5 fallbacks and 232.37 seconds total posterior sampling time. Timeline replay completed 117 turns and ended at search spreads −46, +90, +96, +78, and +227; seed 20264151 replay diverged from the panel’s +33 by 79 points.

## Timeline forensics

Timeline replay completed all five seeds (119 turns). Macondo replay divergence was present: replayed search spreads ended −69, −66, −82, −61, and −3, compared with panel spreads −80, −147, +5, +9, and −3. Keep the panel JSON as the strength result; use replay only to identify patterns.

Observed loss patterns in the replay:

1. Opponent opening and early bingos created large spread swings: BODYwORK (94) at turn 1 on seed 20264131, PEREIONS (74) at turn 8 on seed 20264132, and TORMENTS (62) at turn 4 on seed 20264134.
2. Further opponent bingo plays kept the search seat behind: VIEWS (52) and REdIGEST (70) on seed 20264131; bARNING (68) on seed 20264132; ZAPTIEHS (69) and CRaNKED (108) on seed 20264133.
3. Bingo replies did not consistently recover the spread: the search seat played one bingo on seed 20264131 and two on seed 20264135, yet the latter replay still ended −3 and the former −69.
4. Two seeds moved from positive positions to negative after opponent bingos: seed 20264133 fell from +42 to −27 after ZAPTIEHS, and seed 20264135 fell from +56 to −16 after INEDITED (72).
5. The filter is expensive and weakly selective: it retained 86.3% of particles and required 220.9 seconds total for inference while the panel still lost three games and crossed the crushed threshold.

## Reproduction and provenance

Panel command:

```powershell
$env:SCRABBLE_ENGINE='rust'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
$env:PYTHONUNBUFFERED='1'
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\ex043_macondo_panel.py --experiment-id EX-230 --macondo-opponent macondo-simming --base-seed 20264131 --games 5 --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 12 --search-trials 8 --search-candidate-pool equity_score_union --search-opponent-rack-model counterfactual_choice_filter --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-230_scrun_20264131_5games.json --overwrite
```

Timeline: `experiments/traces/EX-230-screen-timeline.jsonl`, replayed with the same court and seeds from the panel JSON. Panel JSON revision: `24f491e0f00b1419b2217c6eb2da1fdd974bd466`; the working tree was dirty, so this hash does not include EX-230. Full pytest before panel: **438 passed, 1 skipped in 389.00s**. Focused posterior/depth-2 tests: **18 passed**. Rust release build succeeded.

Guardrail command used `--macondo-opponent macondo-hasty-cgp --base-seed 20264151 --games 5` with the same court flags and `--search-opponent-rack-model counterfactual_choice_filter`; output is `experiments/bench-external/EX-230_guardrail_20264151_5games.json`. Its matching timeline is `experiments/traces/EX-230-guardrail-timeline.jsonl`.

Mechanism inspiration: Richards and Amir, [*Opponent Modeling in Scrabble*](https://ijcai.org/proceedings/2007/239). The top-three / 15-point support filter is original implementation logic; no source code or data tables were copied.
