# M1311 rollout action ablation closeout

**Disposition: INCONCLUSIVE; no default change.** Both arms completed all 16 seat-swapped games over the same eight NWL23/WESPA Macondo Zig v1.0.8 clusters. Both independent outcome-excluding audits passed replay, configuration, pairing/deal and the strict 2,050 ms decision ceiling. The paired analysis ran only after both audits passed.

| Measure | Rollout | Forced static |
|---|---:|---:|
| W-D-L | 6-0-10 | 2-0-14 |
| SearchAgent total decision wall time | 9,578.136 ms | 9,948.683 ms |
| Mean SearchAgent game-total decision time | 598.634 ms | 621.793 ms |

Rollout-minus-static match points were **+0.25 per paired cluster**, with the registered 20,000-resample paired-cluster 95% interval **[-0.0625,+0.5625]**. Rollout-minus-static mean spread was **+26.4375**, interval **[-36.125,+96.8125]**. On 43 exact shared public SearchAgent states, actions differed on 16 (**37.2%**). Activation and both point estimates were positive, but the match-point interval crossed zero, so the registered advance gate failed. This bounded screen does not establish rollout superiority or static noninferiority.

The opt-in static action path now used native Rust in both arms; smoke and official runtime telemetry recorded native calls, and no official decision exceeded 2,050 ms. No champion setting changed.

**Provenance correction.** `M1311_source_freeze.json` has a stale `seed_block` string (`20302936-20302943 RESERVED_NOT_INVOKED`) copied from M1310. M1311's preregistration and pre-invocation seed ledger reserved `20302948-20302955`; the executed panel records, the independent audit invocation and the paired analysis all confirm exactly those eight seeds. The source hashes and absent-output check in the freeze remain intact. This metadata defect is disclosed and is not used to infer outcomes or modify the registered criterion.

Seeds `20302948-20302955` are consumed; smoke seed `20302956` is consumed separately. Evidence: `M1311_native_rollout_action_ablation_preregistration.md`, `M1311_smoke5_summary.json`, `M1311_smoke_activation.json`, `M1311_source_freeze.json`, both official panel/audit artifacts and `M1311_summary.json`.

Next route: develop idea 1 in `LUNA_ENGINE_IDEAS_04.md`: measure bounded KLV2 leave and sampled opponent-reply coefficient response with the score coefficient fixed at one, first on fresh public positions and independent terminal continuations. Keep actual W/D primary and preserve the current champion pending a separate fresh-seed confirmation.
