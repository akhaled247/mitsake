# M1253 current-default baseline vs Macondo 1.0.8 Elite

Date: 2026-12-21

## Question

At a matched CPU budget, does Mitsake's current production-default SearchAgent score more match points per game than Macondo Zig 1.0.8 `go auto` on NWL23?

This is a baseline-strength diagnostic, not a candidate-vs-champion adoption test. It establishes the current result against the repository's highest operational opponent after M1251 stopped at a telemetry integrity error. M1251's invoked seeds are retired and its outcomes remain unopened; this protocol uses a fresh cohort and the corrected M1252 charged-clock telemetry.

## Engines and resources

- Mitsake: current local Rust SearchAgent defaults, explicitly fixed to 6 candidates × 4 trials, depth 1, `legacy` rollout utility, `max_score` reply evaluation, exact endgame threshold 6, four workers, NWL23. No opt-in experimental allocator or evaluator flags.
- Opponent: Macondo Zig 1.0.8, SIU `go auto`, `macondo-tf` NWL23 value model, four engine threads and one ONNX thread. The pinned runtime and model files are under `.tools/macondo-v1.0.8/unpacked/` and remain local.
- Machine: AMD Ryzen 7 PRO 8840HS, Windows 11 Pro. CPU only; no remote service or GPU.
- Rules and lexicon: standard English Scrabble, local NWL23 for both engines.
- Actor clocks: 2,000 ms per decision for each engine. Mitsake uses cooperative move-generation deadline enforcement with a 20 ms reserve; Macondo uses 2,000 ms SIU movetime with a 20 ms external-stop reserve and 100 ms stop grace. Hard actor-event ceiling is 2,200 ms.
- Workers: four for each engine. Record charged decision wall by actor and total thinking time per game; watchdog time is not thinking time.

Macondo's December 2026 release notes say the Zig engine replaced the previous Go search engine and its transformer value nets are used in move evaluation and simulations. The default NWL23 model is present locally. M1253 therefore treats this exact pinned runtime/model as the current Elite opponent, not as a proxy for older v0.13.x results. References: [Macondo v1.0.8 changelog](https://macondo.xword.club/changelog.html), [Macondo transformer evaluation report](https://www.cesardelsolar.com/posts/2026-10-18-transformer-scrabble/).

## Cohort and frozen analysis

Run 40 independent seed clusters, `20302707–20302746`, as 80 adjacent seat-swapped games. Each pair uses the same seed and preserves both initial engine racks and bag order across the seat swap. The search seat is seat 0 on the first game of each pair and seat 1 on the second.

Primary outcome is the SearchAgent's match-point rate (win = 1, draw = 0.5, loss = 0), averaged within seed pair. Report all W-D-L counts. Estimate a two-sided 95% percentile interval by 20,000 cluster-bootstrap resamples of the 40 paired seed clusters, bootstrap seed `125303021`. A positive head-to-head result requires the interval's lower bound to exceed 0.5. Mean spread and its paired-cluster interval are supporting diagnostics. Report mean game-total decision time per engine and the SearchAgent/Macondo total-time ratio.

No strength data may be inspected before the outcome-excluding integrity audit passes. The audit requires all 80 games terminal, every recorded action legally replayed from the seeded initial state, exact seed and seat mapping, preserved paired deals, every actor decision at or below 2,200 ms, the expected engine/version/model and four-worker configuration, and per-turn clocks reconciled to each game's summary arrays. Any integrity failure permanently retires the seed block and permits no outcome analysis or replacement games.

This baseline makes no candidate or champion-promotion claim. It does not establish superiority against Macondo v0.13.8, v0.13.9, Quackle, or MAGPIE. If the primary interval does not clear 0.5, the result is inconclusive or negative for this exact current-default configuration; spread and timing remain diagnostic.

## Seed and artifacts

Reserve `20302707–20302746` as `RESERVED_NOT_INVOKED` before invocation. Mark it `INVOKED_RETIRED` immediately before the first game. Mark it `CONSUMED` only after the full panel, independent outcome-excluding integrity audit, and frozen aggregate summary all pass. No retry, resume, or replacement seed is allowed.

Freeze the exact local source, dependencies, Macondo binary/data/model, and output paths before invocation. Keep panel progress and outcomes sealed during collection. Artifacts use prefix `M1253_*` in `ai-vault-scrabble/AI_Vault/experiments/`.
