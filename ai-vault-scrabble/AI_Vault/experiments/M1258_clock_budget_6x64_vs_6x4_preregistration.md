# M1258: native 6x64 vs 6x4 under matched Macondo clock

Date: 2026-12-21

## Question and prospective decision rule

Does letting the current native SearchAgent complete up to 64 trials per each of its six equity-ranked roots improve match points over its production 6x4 search against the pinned Macondo Zig 1.0.8 NWL23 Elite configuration, when both receive the same 2,000 ms decision clock?

The primary statistic is the mean per-seed-cluster difference in SearchAgent match points between the 6x64 candidate and 6x4 control. A cluster contains both seat-swapped games and has one candidate MP and one control MP; each is the mean of its two game outcomes (win 1, draw 0.5, loss 0). The candidate advances only if the two-sided 95% percentile interval from 20,000 paired-cluster bootstrap resamples has a lower bound above zero. Bootstrap seed: 125803021. This is a candidate strength comparison, not champion promotion. Spread, absolute MP versus Macondo, and total thinking time are supporting metrics. No change to the rule after outcomes.

## Engines and matched resources

- Baseline: current local native SearchAgent, 6 candidates x 4 trials, depth 1, `equity` candidate pool, `legacy` rollout utility, `max_score` replies, score-sacrifice guard on.
- Candidate: same SearchAgent and settings, 6 candidates x 64 trials. Search stops at the same cooperative 2,000 ms decision deadline with a 20 ms reserve; completed trials determine the best-so-far action.
- Opponent: pinned Macondo Zig v1.0.8 SIU `go auto`, `macondo-tf` model, four engine threads and one ONNX thread.
- Hardware: AMD Ryzen 7 PRO 8840HS, Windows 11 Pro, CPU only. Both arms use the same local NWL23 lexicon and KLV2 table, rules, dependencies, workers, and opponent assets.
- Macondo receives 2,000 ms per decision, 20 ms external stop reserve and 100 ms stop grace. Integrity ceiling is 2,200 ms per actor decision. Record charged actor decision wall from completed turn telemetry and per-game totals; watchdog time is not thinking time.

## Cohort and analysis

Use 40 independent seed clusters, each as 80 adjacent seat-swapped games per arm. Candidate and control use the same fresh cluster seeds, and each arm preserves both initial engine racks and bag order across its seat swap. Search plays seat 0 in the first game and seat 1 in the second. Both full arms run once; no retries, resume, replacement seeds, or interim outcome inspection.

Before outcome analysis, independently audit each arm for 80 terminal games, legal replay from the seeded initial state, exact seed/seat mapping, preserved paired deals, engine/model/worker/clock metadata, actor time <=2,200 ms, and turn-clock reconciliation. Also verify both arms share the same 40 seeds and have the preregistered 6x4 vs 6x64 configuration. Any integrity failure permanently retires the block and bars all strength analysis.

After both audits pass, compute arm W-D-L, per-cluster MP, paired MP delta and its frozen bootstrap interval, mean spread and paired spread interval, and total SearchAgent/Macondo thinking time per game. Report the candidate's absolute MP versus Macondo, but the registered advancement test remains the paired candidate-minus-control MP interval. The M1253 current-default baseline (35-0-45) is context only, not a substitute for the fresh control arm.

## Seed and artifacts

Reserve the fresh 40-cluster block `20302747-20302786` as `RESERVED_NOT_INVOKED` before invoking either arm. Mark `INVOKED_RETIRED` immediately before the first control game; consume only after both arms, both integrity audits, the cross-arm seed/configuration check, and frozen analysis summary pass. Any invoked failure retires the whole block.

Freeze current sources, native extension, lexicon/KLV2, Macondo binary/data/model, and output paths before invocation. Keep per-game progress, stdout, panel summaries and turn outcomes sealed until both independent audits pass. Artifacts use prefix `M1258_*`.
