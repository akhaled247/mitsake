# M466: Larger independent replication of bounded root PVS

Date: 2026-11-12  
Status: **Preregistered replication passed; candidate advances only to a 5-game Macondo screen**  
Candidate: bounded native exact root PVS mode 13 vs baseline mode 0

## Cohort and correctness

Collected 360 fresh mobility-policy games on seeds `20267765-20268124` in 72 fixed five-game batches. All 72 completed in 6,995.802 seconds; no retries or replacements. The public audit passed with 533 eligible exact positions in 267 distinct game groups. Analysis completed in 781.238 seconds.

Across all 533 positions and three deadlines, every move was legal and every completed solve matched the unbounded exact oracle. The frozen correctness gate passed.

## Preregistered primary result

Primary endpoint: per-game-group difference in completion fraction (PVS minus baseline), analyzed by exact one-sided sign tests on non-tied groups and Holm correction across the three budgets.

| Deadline | Baseline / PVS completions | PVS-only / baseline-only positions | Better / worse / tied groups | Mean group delta | Bootstrap 95% interval | Holm p, PVS better | Wall GM | Paired completed-node GM |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 100 ms | 284 / 312 | 32 / 4 | 32 / 4 / 231 | +0.0474 | [0.0256, 0.0708] | 0.00000194 | 0.965 | 0.943 |
| 300 ms | 380 / 410 | 30 / 0 | 30 / 0 / 237 | +0.0512 | [0.0331, 0.0712] | 0.00000000279 | 0.903 | 0.871 |
| 1,000 ms | 471 / 484 | 13 / 0 | 13 / 0 / 254 | +0.0250 | [0.0122, 0.0406] | 0.000122 | 0.859 | 0.814 |

No budget had Holm-adjusted significant harm (all negative-test adjusted p-values were 1.0). All three adjusted positive tests passed `p < .05`; therefore M466 passed its preregistered primary validation gate.

## Interpretation and limits

This independently replicates a bounded exact-search compute benefit across a much larger, fresh cohort and addresses M465's sparse-discordance problem. The result is limited to completion of small exact endgames at fixed per-search deadlines. It does not show better move choices in ordinary play or stronger whole-game results against Macondo.

Advance to a preregistered five-game equal-budget Macondo exploration screen. Do not change production defaults or claim ladder progress. If the screen is promising, a separate 20-game exploration confirmation may be preregistered under the project policy. Promotion still requires the frozen EX-182 court and its existing significant-win threshold.

## Reproduction

- Collection: `mitsake/.venv/Scripts/python.exe mitsake/scripts/m466_generator_supervisor.py`
- Public audit: `mitsake/.venv/Scripts/python.exe mitsake/scripts/m466_public_audit.py`
- Analysis preflight: `mitsake/.venv/Scripts/python.exe mitsake/scripts/m466_bounded_pvs_validation_analysis.py --preflight`
- Analysis: `mitsake/.venv/Scripts/python.exe mitsake/scripts/m466_bounded_pvs_validation_analysis.py`
- Machine-readable row outcomes and tests: `M-466_bounded_pvs_validation_results.json`; manifests and public audit are adjacent.
