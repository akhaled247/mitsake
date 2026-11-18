# M632 independent confirmation result

**Status:** phase-conditioned Macondo action prediction confirmed on the registered fresh cohort. This is not playing-strength evidence and does not change search defaults, champion, or the official EX-182 rung.

## Frozen confirmation and integrity

Seeds 20270843-20270862 completed in 580.14 seconds. The frozen map was T=6 for `bag_count_before >= 10` and T=4 for `<10`; there was no refit. The repository venv and actual native binary were frozen and preflighted. All 42 frozen input hashes and the panel/turn artifacts passed before analysis. All 20 games were terminal; legal action replay, phase support, true Macondo rack handling, no-search-rack-leak checks, and tile conservation passed.

## Primary result

| Measure | Result |
|---|---:|
| Confirmation games | 20 |
| High-bag plays / games | 173 / 20 |
| Low-bag plays / games | 55 / 20 |
| Phase model minus fixed T4 log likelihood | **+0.1895 nats/play** |
| Game-cluster bootstrap 95% interval | **[+0.0811, +0.3080]** |
| Registered confirmation rule: mean >=+0.02 and lower endpoint >+0.05 | **Pass** |

Together with development, the frozen evidence supports a public bag-phase-conditioned static-equity softmax as a predictive model of Macondo v0.13.9 `SIMMING_BOT` choices under the 12-second helper context and sampled game distribution. It does not establish that using the model in Mitsake search improves competitive results. A separate matched-compute playing-strength experiment is required before any search/default change.

## Descriptive top-K support

| K | Observed-action coverage | Mean fixed-T4 probability mass |
|---:|---:|---:|
| 4 | 46.1% | 63.0% |
| 8 | 58.8% | 72.5% |
| 16 | 70.6% | 80.7% |

This secondary metric is descriptive and did not alter model selection or the confirmation gate.

## Artifacts and reproduction

- Confirmation freeze: `M-632_confirmation_freeze.json`, SHA-256 `77b14f7d5fbd47e14ccee08e5152df8a174829e854e66b81268ebe03304bde46`.
- Collection manifest: `M-632_confirmation_collection_manifest.json`, SHA-256 `fd5b7cbd2095cc8a3fda83fdd28bd4cd0aadd96d4e9f5fc832d45591f7f332c3`.
- Panel SHA-256 `18adc51e12e991853af3f469eb5c0e9be09d718b001c6baadebf78b0cc6c7517`.
- Turn stream SHA-256 `cddbab4d73255285631a14fb2a420f91e852c24552749e9f2c31e9a0b09aaef2`.
- Confirmation analysis and integrity audit preserve per-game deltas and the preanalysis hash gate. Support diagnostic: `M-632_confirmation_support_diagnostic.json`.
- Re-score only the preserved, completed panel with `mitsake/.venv/Scripts/python.exe mitsake/scripts/m632_score_phase_policy.py confirmation`; the output path is intentionally write-once.
