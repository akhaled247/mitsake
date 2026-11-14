# M-377: paired sequential move identification results

## Verdict

**Preregistered diagnostic signal observed.** Across 36 complete fresh roots, paired sequential halving selected candidates with lower holdout simple regret than independent uniform allocation at the same 384 native evaluations per method. Four roots hit the frozen 240-second cap and were excluded without retries or partial metrics. This is evidence about candidate identification under the frozen depth-2 diagnostic, not playing strength or production value.

## Integrity and sample

- Fresh M-357 `macondo-simming` cohort: 40/40 games, seeds `20266679-20266718`, balanced seats, no truncation.
- M-310 integrity passed: 515/515 valid search-turn unseen-multiset checks; zero privacy violations.
- Forty eligible earliest-per-game full-rack, bag-positive roots selected; 36 completed, four timed out at 240 seconds (seeds `20266685`, `20266697`, `20266705`, `20266708`). The preregistered minimum of 30 was met.
- Each method used exactly 384 discovery evaluations/root. The four methods shared no discovery budget; all 12 candidates were evaluated on 256 separate common holdout worlds/root.
- Frozen analyzer and inputs are identified by the SHA-256 fields in `M-377_paired_sequential_move_identification.json`.

## Primary result

The preregistered contrast is paired-sequential regret minus independent-uniform regret, averaged over complete roots. Negative favors paired sequential.

| Contrast | Mean regret difference | Root bootstrap 95% interval | Registered signal |
| --- | ---: | ---: | --- |
| Paired sequential − independent uniform | **−2.068** points | **[−3.629, −0.635]** | **Pass**: mean ≤ −2 and upper endpoint < 0 |

Bootstrap: 10,000 root resamples, seed `3770001`. This meets the frozen diagnostic threshold. It does not establish a formal sequential stopping guarantee.

## Descriptive method results

| Method | Mean holdout regret | Median | Holdout oracle matches | Mean discovery time/root |
| --- | ---: | ---: | ---: | ---: |
| Independent uniform | 2.833 | 0 | 19/36 (52.8%) | 8.019 s |
| Paired uniform | 1.529 | 0 | 23/36 (63.9%) | 7.997 s |
| Independent sequential halving | 1.241 | 0 | 20/36 (55.6%) | 8.070 s |
| Paired sequential halving | **0.765** | 0 | **25/36 (69.4%)** | 8.035 s |

The secondary mean regret deltas were −1.304 points for paired uniform vs independent uniform, −1.592 for independent sequential vs independent uniform, −0.764 for paired sequential vs paired uniform, and −0.476 for paired sequential vs independent sequential. These are descriptive only; no extra inferential claims were preregistered. The mean observed discovery time was essentially equal across methods, and every method used the same evaluation count.

## Interpretation and limits

The result is consistent with both shared-world pairing and adaptive allocation helping candidate selection; descriptively, each alone reduced regret relative to independent uniform, and their combination had the lowest observed regret. The study does not isolate a causal interaction between pairing and racing, and the secondary comparisons have no inferential status.

The holdout oracle is the best of these 12 candidates under 256 sampled worlds and the existing fixed depth-2 evaluator. It is not a game-theoretic oracle. The result does not show better opponent outcomes, stronger play, robustness to another evaluator or root distribution, reliable online stopping, or lower compute. Four capped roots also limit the sample to 36 games.

No candidate was promoted. Champion, production defaults, EX-182 court, and M-301 seal are unchanged.

## Reproduction

From `mitsake/`, after M-310 integrity has passed:

```powershell
..\.venv\Scripts\python.exe scripts\m310_live_data_audit.py --panel-json ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\M-377_paired_sequential_observation_20266679_40games.json --turn-jsonl ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-377_paired_sequential_observation_20266679.jsonl --experiment-id M-377-observation --output-json ..\ai-vault-scrabble\AI_Vault\experiments\M-310_live_data_audit_20266679_M377.json
python scripts\m377_paired_sequential_move_identification.py --panel ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\M-377_paired_sequential_observation_20266679_40games.json --trace ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-377_paired_sequential_observation_20266679.jsonl --integrity ..\ai-vault-scrabble\AI_Vault\experiments\M-310_live_data_audit_20266679_M377.json --output ..\ai-vault-scrabble\AI_Vault\experiments\M-377_paired_sequential_move_identification.json
```

Primary artifact: `M-377_paired_sequential_move_identification.json`; preregistration: `M-377_paired_sequential_move_identification_preregistration.md` and `.json`.
