# M640 development result: leave-value action likelihood

**Date:** 2026-11-15. **Primary family:** Data, opponent characterization, and empirical behavioral models. **Disposition:** frozen validation gate passed; conditional confirmation authorized. This is action-prediction evidence only.

## Frozen cohort and integrity

The preregistered 60-game NWL23 Macondo v0.13.9 `SIMMING_BOT` block (seeds 20270983-20271042) completed at the 16-ply cap in 1,098.68 seconds under the 12-second helper context. The split remained game-disjoint: 30 training games and 30 validation games. The scorer replayed 960 turns and 432 uniquely legal Macondo plays, including 48 validated exchanges. All 432 plays were high-bag eligible; all 60 games contributed. Rack/tile conservation and KLv2 leave identity passed; no search-rack leakage was found.

The initial scorer invocation stopped with a `NameError` before evaluating any gamma or writing analysis. The failure and unchanged correction are documented in `M-640_analysis_correction.md`; corrected scorer source and all collected inputs were frozen before the single successful analysis. No score was produced by the failed invocation.

## Registered model selection and validation

The training-only equal-game likelihood selected **gamma=1.25** from the preregistered grid. The fixed baseline is gamma=1 with T6. On 215 eligible plays across 30 held-out games:

| Measure | Result | Gate |
|---|---:|---:|
| Candidate minus baseline log likelihood | **+0.04678 nats/play** | >= +0.02 |
| 95% game-cluster bootstrap interval | **[+0.00531, +0.09572]** | lower endpoint > 0 |
| Eligible plays / game groups | 215 / 30 | >= 150 / 20 |

All frozen validation gates passed. This supports only improved held-out prediction of Macondo v0.13.9 `SIMMING_BOT` high-bag action choices under this sampled trajectory distribution. It does not show better rack inference, move choice, competitive strength, or portability to other Macondo configurations.

## Confirmation and limits

The frozen gamma=1.25 is confirmed on fresh seeds 20271043-20271062, with the same 16-ply/12-second setup. Do not refit gamma or use the validation outcomes to change features, thresholds, or acceptance criteria. Confirmation remains conditional on its preregistered support and compute gates. No search integration, default, champion, EX-182 baseline, or promotion status changes.

## Artifacts

- Preregistration and seeds: `M-640_leave_value_choice_preregistration.md`, `M-640_seed_reservation.md`.
- Initial freeze (superseded before collection): `M-640_development_freeze.json`.
- Corrected collection freeze: `M-640_development_freeze_v2.json`, SHA-256 `6dd02aa22cf7767984d2c962e1a0dc30c4e985136aa85f5f8c4c0d66858119f9`.
- Collection manifest: `M-640_development_collection_manifest.json`, SHA-256 `59be5664801066f1541f63cfb690b94370c7669d7445cf0c8775c3ab5bfd6853`.
- Analysis correction and pre-score freeze: `M-640_analysis_correction.md`, `M-640_analysis_freeze.json` (SHA-256 `eaaecc101f2403be122db335bfa0dd755aa07054be77e70a57f3bc3f4b4795aa`).
- Analysis JSON: `M-640_development_analysis.json`, SHA-256 `19928edda3b59cb474ee18f2e5a4adcfbf9499244838dc5940681657a6b77baa`.
- Panel/turns/log: `bench-external/M-640_development_20270983_60games.json`, `_turns.jsonl`, `.log`; turns SHA-256 `0c8ed38955cb00fc98519b40a82cddb298f9c2b0d51530862f15ccaecc5b0e6c`.
- Collector/scorers: `mitsake/scripts/m640_collect.py`, `m640_freeze.py`, `m640_score.py`, `m640_score_v2.py`.

The development seed block is spent. Conditional confirmation seeds 20271043-20271062 are now authorized and remain reserved only for this fixed-gamma test.
