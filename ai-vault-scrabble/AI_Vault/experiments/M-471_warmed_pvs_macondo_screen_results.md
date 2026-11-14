# M471 result: deadline gate passes; compute and mechanism gates fail

## Disposition

**No advancement to a 20-game confirmation.** Both five-game panels completed within the combined cap, every game completed, and no Mitsake decision exceeded the registered 1,200 ms limit. However, treatment mean total Mitsake decision compute was 12.24% above control (outside the +/-5% gate), and the panels exposed only three exact-eligible decisions total (below five). The non-crushing spread screen passed, but neither that point estimate nor the completion count establishes strength.

## Frozen gate results

| Gate | Control | Treatment | Result |
| --- | ---: | ---: | --- |
| Completed games | 5/5 | 5/5 | Pass |
| Truncated games | 0 | 0 | Pass |
| Search decisions over 1,200 ms | 0/57 | 0/60 | Pass |
| Maximum observed decision | 1,182.433 ms | 1,089.712 ms | Pass |
| Native/trie warmup (reported outside decisions) | 1,299.052 ms | 1,269.293 ms | Recorded |
| Exact-eligible decisions | 1 | 2 | 3 total; exposure gate fails (<5) |
| Exact completions | 1 | 2 | +1 treatment, descriptive only |
| Actual SearchAgent decision time per game, mean | 8,189.528 ms | 9,191.948 ms | **Fail**; treatment +12.24% |
| Mean final spread | -55.8 | -67.0 | Treatment-control -11.2; above -40 non-crushing screen |

Paired treatment-minus-control spreads by seed were: `20268136 -6`, `20268137 -104`, `20268138 +91`, `20268139 -71`, and `20268140 +34` (mean -11.2; range -104 to +91). The five-game screen was not powered to support a strength claim. The strict progression rule requires every gate; no 20-game confirmation is authorized by M471.

## Runtime provenance erratum

Post-run audit found that the M471 freeze pinned `.tools/macondo-cgp-bot-seeded.exe`, but the runtime resolver `cgp_bot_helper_path()` actually invokes `.tools/macondo-cgp-bot.exe`. The latter's SHA-256 is `ac5aced7a012e834bdc17396c8f4d0b2846df1798d6605f2a7eaec4883b91264`; Go build metadata identifies Macondo v0.13.8 and helper revision `e619cded36b59a82ee01fdfc433e974980f55d6f` (built 2026-10-18, modified tree). The supervisor did not set `MACONDO_BOT_SEED`. Source inspection confirms the newer seeded helper supports deterministic RNG seeding, but M471 did not use it. Therefore paired runs shared initial Mitsake game seeds and seats but did **not** share Macondo simulation random streams. The captured screen remains a valid exploratory run under the same Macondo policy family and compute settings, but its paired spread is noisier and its runtime helper provenance was not fully frozen. Do not interpret the paired point estimate as a reliable mode effect.

This erratum does not change M471's preregistered gates or outcomes. The independent feasibility gates already failed on compute matching and exact-state exposure. A future panel must pin and use the seeded helper with deterministic per-state seed derivation, and validate repeatability before games.

## Artifacts

- [Preregistration](M-471_warmed_pvs_macondo_screen_preregistration.md)
- [Implementation freeze](M-471_implementation_freeze.json)
- [Supervisor record](M-471-panel/M-471_supervisor.json)
- [Control report and turns](M-471-panel/M-471_control.json), [control telemetry](M-471-panel/M-471_control.jsonl)
- [Treatment report and turns](M-471-panel/M-471_treatment.json), [treatment telemetry](M-471-panel/M-471_treatment.jsonl)
- [Supervisor and panel logs](M-471-panel/)
- [Runtime provenance erratum](M-471_runtime_provenance_erratum.md)

No champion, production default, or EX-182 court changed.
