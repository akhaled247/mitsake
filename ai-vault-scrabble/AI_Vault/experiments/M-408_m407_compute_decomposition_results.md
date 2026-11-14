# M-408 retrospective M-407 compute decomposition

## Data integrity and scope

This is a descriptive analysis of M-407 telemetry only. The control and treatment public traces contained 56 and 59 Mitsake search decisions, matching their panel diagnostics exactly. Trace elapsed-time sums differed from panel full-decision totals by only 3.2ms for each arm. No score, spread, winner, move identity or hidden-rack field was used in this analysis. M-407's no-go and all frozen gates remain unchanged.

## Compute decomposition

| Aggregate | Control | Treatment | Treatment minus control |
| --- | ---: | ---: | ---: |
| Search decisions | 56 | 59 | +3 |
| Full decision wall time | 305.13s | 283.48s | -21.65s |
| Full decision ms per search decision | 5,448.7 | 4,804.7 | -644.0 |
| Native search time | 301.14s | 269.04s | -32.10s |
| Posterior time | 0 | 11.84s | +11.84s |
| Other full-decision time (root/Python/outer residual) | 3.98s | 2.60s | -1.38s |
| Full depth-2 trials | 40,161 | 40,490 | +329 |
| Depth-1 fallback trials | 9,711 | 7,222 | -2,489 |
| Cap hits | 29 | 27 | -2 |
| Deadline overruns | 27 | 23 | -4 |

The arithmetic accounts for the arm-level gap: the treatment's 11.84s posterior work is more than offset by 32.10s less native search time and 1.38s less residual time, yielding 21.65s less total decision time. The treatment completed slightly more full depth-2 trials overall, but made three more search decisions and used fewer depth-1 fallback trials. These counters do not identify a causal mechanism.

## Public phase summaries

Trace-only elapsed time grouped by bag count:

| Public bag-count phase | Control count / mean ms | Treatment count / mean ms | Mean delta ms |
| --- | ---: | ---: | ---: |
| >30 | 31 / 5,923 | 32 / 5,651 | -273 |
| 8–30 | 14 / 5,759 | 14 / 5,727 | -32 |
| <=7 | 11 / 3,717 | 13 / 1,730 | -1,987 |

About 18.4s of the 21.65s arm-level wall-time difference falls in the low-bag phase. The arms reached different public states and followed different game trajectories, so the large within-phase difference is descriptive only. M-407 traces do not expose per-turn posterior fallback reasons, so the six budget-expiration fallbacks cannot be assigned to a phase.

## Interpretation and next experiment

The observed compute mismatch is dominated by lower native-search time on treatment game trajectories, not by posterior time: the posterior added 11.84s, while native search fell by 32.10s. Low-bag public turns coincide with most of the difference. M-407 fails the frozen compute gate even though both arms had the same per-decision deadline; this analysis does not repair eligibility.

The next algorithmic question is whether the current fixed 48-trial limit leaves useful decision-clock capacity unused on some roots. A deadline-aware continuation policy could allocate extra root-search effort to uncertain moves while remaining inside the same 6,000ms maximum. This is a new algorithm family, not a way to retune M-407; it needs its own preregistration, equal-budget comparison and independent seeds. Preserve M-407 as a no-go and keep the native-budgeted posterior opt-in.

## Reproduction and artifacts

Run from `mitsake/`:

```powershell
.\.venv\Scripts\python.exe scripts\m408_m407_compute_decomposition.py `
  --control-panel ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\M-407_control_20267130_5games.json `
  --treatment-panel ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\M-407_treatment_20267130_5games.json `
  --control-trace ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-407_control_20267130.jsonl `
  --treatment-trace ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-407_treatment_20267130.jsonl `
  --output ..\ai-vault-scrabble\AI_Vault\experiments\M-408_m407_compute_decomposition_results.json
```

See the M-408 preregistration, pre-analysis freeze, results JSON and analysis manifest. No strength inference or gate changes.
