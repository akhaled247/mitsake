# M-408 preregistration: retrospective M-407 compute decomposition

## Question and limits

M-407's treatment mean full-decision time was 11.82% below control, outside the frozen +/-5% gate, despite M-406 showing near-parity on ordinary identical states. M-408 asks whether this arm-level gap is numerically dominated by posterior update time, native search time/work, or different public turn/phase mix.

This is a retrospective descriptive analysis of M-407's already-frozen public traces and panel telemetry. It cannot repair the failed gate, estimate strength, authorize a confirm, or serve as independent evidence. Do not alter any M-407 thresholds or exclusions.

## Frozen inputs and permitted fields

Use only M-407 control/treatment public turn traces, panel numeric telemetry, and passing M-310 audit summaries. Include only Mitsake `search` rows. Do not read final scores, spreads, winner/outcome fields, Macondo hidden racks, or evaluation labels during decomposition.

Use panel JSON numeric telemetry for arm/game aggregates of full decision wall time, posterior sampling time/update/fallback/particles/ESS, root generation, native search time, completed full and depth-1 fallback trials, cap hit and deadline overrun. Use trace rows only for available public numeric fields (decision elapsed time, turn index, bag count); report unavailable per-turn posterior/search counters as unavailable rather than inferring them. Do not reconstruct omitted data from hidden or outcome fields.

## Preregistered summaries

1. Reconcile each trace's search-decision count against panel JSON. Compare trace elapsed-time sum against panel full-decision total and report any instrumentation delta; if decision counts differ, stop and classify the decomposition invalid.
2. Report by arm and game: trace decision count and mean/median/p90 elapsed time; panel aggregate posterior time, native time, full/fallback trials, cap-hit rate and deadline-overrun rate.
3. Stratify trace decision elapsed time by public game phase only: bag count >30, 8–30, and <=7. Do not form post hoc subgroups by observed outcome or score.
4. Report arm-level difference arithmetic and whether the observed wall-time gap coincides with different decision counts/phase mix or with posterior/native aggregate time. Because arms follow different game trajectories and posterior/search metrics are only arm/game aggregates, do not make causal claims from subgroup differences.
5. Report the aggregate count of treatment budget-expiration fallbacks and public phase counts; do not identify individual moves or inspect outcomes.

No significance tests or threshold decisions are permitted. Findings are hypotheses for a future fresh, preregistered experiment only. M-407 remains no-go; seeds 20267130–20267134 remain spent.

## Reproduction and provenance

Freeze this analysis specification, input hashes and deterministic analysis script before parsing turn-level rows. Preserve the script, descriptive JSON, report, and SHA-256 manifest. No engine source or experiment settings change.
