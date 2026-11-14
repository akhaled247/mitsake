# M-386 — fresh-position paired racing results

## Disposition

**Fresh-position move-identification signal.** The preregistered regret gate passed on a new 40-game public-position cohort. This confirms the M-385 low-budget selection result across new positions. It does not show higher game win rate or authorize production promotion.

## Cohort and integrity

The reserved seeds `20266819-20266858` produced 40 complete, balanced-seat observation games against the frozen `macondo-simming` configuration. M-310 passed all 40 games, with 477 public unseen-multiset checks and zero privacy violations/exclusions. The frozen filter selected 40 earliest eligible positions, one per game. All root identifiers were unique; all four methods completed on all 40 roots with exactly 96 candidate-world evaluations per method. There were no per-root timeouts or incomplete analyses. Summed root-analysis time was 3,417.8 seconds, within the three-hour cap.

## Primary result

Paired sequential minus independent uniform mean holdout regret was **−3.196 points**, with the preregistered root-bootstrap 95% interval **[−4.957, −1.534]** (10,000 resamples, seed `3860001`). The unchanged gate required a mean contrast at most −2 and a 95% upper endpoint below zero; both conditions passed.

| Method | Mean regret | Median regret | Oracle matches | Mean elapsed/root |
| --- | ---: | ---: | ---: | ---: |
| Independent uniform | 4.408 | 1.478 | 17/40 (42.5%) | 2.383 s |
| Paired uniform | 2.409 | 0.000 | 25/40 (62.5%) | 2.336 s |
| Independent sequential | 2.719 | 0.000 | 23/40 (57.5%) | 2.348 s |
| Paired sequential | 1.212 | 0.000 | 28/40 (70.0%) | 2.271 s |

All methods used the same 12 legal candidates, 96 discovery evaluations and 256 shared holdout worlds per root. Runtimes were similar in this sample. Secondary arm contrasts are descriptive; only paired sequential versus independent uniform had a registered inferential gate.

## Interpretation and limits

The fresh cohort reproduces the M-385 low-budget signal. Paired uniform also improves descriptively over independent uniform, while paired sequential has the lowest observed regret. This pattern is consistent with common-world coupling reducing comparison noise and sequential allocation contributing additional benefit. M-386 does not isolate a causal decomposition with inferential claims; its registered primary contrast is the combined paired-sequential method versus independent uniform.

The 256-world oracle is a finite-sample maximum over only 12 candidates under the same fixed depth-2 evaluator. Results establish move-identification performance on this public-position distribution, not end-to-end Scrabble strength. No game outcomes or opponent hidden racks were inputs to the M-386 runner. A separate online match study against credible opponents is needed before claiming competitive gain.

## Reproduction and artifacts

From `mitsake/`, after the frozen native extension is on `PYTHONPATH`:

```powershell
python scripts/ex043_macondo_panel.py --base-seed 20266819 --games 40 --experiment-id M-386-observation --macondo-opponent macondo-simming --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\M-386_observation_20266819_40games.json --turn-jsonl-out ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-386_observation_20266819.jsonl --include-search-rack-in-turns --search-trials 48 --search-candidates 12 --search-rollout-depth 2 --search-rollout-depth-ms-cap 6000 --search-exact-endgame-tile-threshold 6 --search-depth2-objective spread --search-depth2-transition legacy --search-depth2-rack-sampling uniform --search-clock-policy flat --search-depth2-allocator uniform
python scripts/m310_live_data_audit.py --panel-json ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\M-386_observation_20266819_40games.json --turn-jsonl ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-386_observation_20266819.jsonl --experiment-id M-386-observation --output-json ..\ai-vault-scrabble\AI_Vault\experiments\M-310_live_data_audit_20266819_M386.json
python scripts/m386_fresh_position_paired_racing.py --trace ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-386_observation_20266819.jsonl --audit ..\ai-vault-scrabble\AI_Vault\experiments\M-310_live_data_audit_20266819_M386.json --output ..\ai-vault-scrabble\AI_Vault\experiments\M-386_fresh_position_paired_racing_results.json
```

Raw root-level results and the progress journal are preserved beside this report. `M-386_fresh_position_paired_racing_analysis.json` records completion checks and SHA-256 provenance. The preregistration and implementation freeze remain unchanged. The seed block is consumed; next unused seed is `20266859`.
