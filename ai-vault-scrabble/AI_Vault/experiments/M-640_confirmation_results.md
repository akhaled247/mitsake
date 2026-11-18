# M640 independent confirmation result

**Date:** 2026-11-15. **Primary family:** Data, opponent characterization, empirical behavioral models (family streak 1). **Disposition:** confirmation inconclusive; no strategy or strength inference.

## Frozen confirmation and integrity

The development-selected gamma was **1.25** and was not refit. The independent 20-game NWL23 Macondo v0.13.9 `SIMMING_BOT` block (seeds 20271043-20271062) completed at the 16-ply cap in 386.22 seconds under the frozen 12-second helper context. The scorer replayed 320 turns and 150 uniquely legal Macondo plays, including 10 validated exchanges. There were 149 eligible high-bag plays from 20 games. KLv2 leave identity and tile/rack conservation passed; zero search-rack leakage was found.

## Registered primary result

| Measure | Result | Confirmation gate |
|---|---:|---:|
| Frozen gamma | 1.25 | fixed from development |
| Candidate minus gamma=1/T6 log likelihood | **+0.02369 nats/play** | >= +0.02 |
| 95% game-cluster bootstrap interval | **[-0.01139, +0.06283]** | lower endpoint > 0 |
| Eligible plays / game groups | 149 / 20 | >= 100 / 15 |

The point and support gates passed, but the confidence-interval lower endpoint crossed zero. The registered confirmation result is therefore `INCONCLUSIVE_OR_INFEASIBLE`, not a confirmation. It also does not meet the falsification condition (upper endpoint <= 0). Treat the positive point estimate as descriptive only; do not refit gamma, pool development and confirmation for a new claim, or collect replacement seeds.

## M640 conclusion

Development validation passed (+0.04678 nats/play, 95% game-cluster CI [+0.00531, +0.09572]), but independent confirmation did not clear its lower-bound gate. The leave-value coefficient hypothesis remains inconclusive for Macondo action prediction. No evidence establishes improved rack inference, chosen moves, general playing strength, or transfer to other opponents/configurations. Do not integrate gamma=1.25 into the engine or change any default, champion, EX-182 baseline, or promotion criterion.

Seeds 20270983-20271042 and 20271043-20271062 are spent and retired. Next fresh Macondo seed: **20271063**.

## Artifacts

- Preregistration and seed reservation: `M-640_leave_value_choice_preregistration.md`, `M-640_seed_reservation.md`.
- Development outcome: `M-640_development_results.md`, `M-640_development_analysis.json`.
- Confirmation freeze: `M-640_confirmation_freeze.json`, SHA-256 `2dd714eccdcadfb3149292c7a37f0b499230cea155242c3159a0bef2d635f089`.
- Confirmation manifest: `M-640_confirmation_collection_manifest.json`, SHA-256 `0f038cee3dab75f26cdaca087e76569c03d1b19d88f19c877ad5cead3ec577de`.
- Confirmation analysis: `M-640_confirmation_analysis.json`, SHA-256 `d8cb59ecc237d997b86388ecf2faf02442901e17c754b81855347002e1215d93`.
- Panel: `bench-external/M-640_confirmation_20271043_20games.json`, SHA-256 `24d4bcf88b221d78a564fa756b7660c12502ee0dba4e9b73c315d66c0c9db898`.
- Turn stream: `bench-external/M-640_confirmation_20271043_20games_turns.jsonl`, SHA-256 `46b72a88f76bcc5f43cebdba372e5012372d93a390bedec0718247b1271516f4`.
- Collector/scorer: `mitsake/scripts/m640_collect_confirmation.py`, `m640_freeze_confirmation.py`, `m640_score_confirmation.py`.
