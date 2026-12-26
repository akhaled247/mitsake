# M1455 preregistration: depth2 budget-tail profile

## Question

How often does champion-configuration depth2 6x4 exceed 2,050 ms at the first public root with 7–14 tiles in the bag, and which native stages/cap fallbacks coincide with long calls? M1453 observed one 3,874.171 ms call; M1454 observed one 122.200 ms call with no cap hit. This profile uses only fresh roots and is not a strength experiment.

## Procedure

Use 12 fresh game seeds, one first-eligible root per seed. Follow one shared D1 6x4 SearchAgent decision and one shared Macondo SIMMING decision per common-prefix turn until the first eligible SearchAgent root. Clone agent state. Time D1 control and D2 candidate (6x4, 1,800 ms rollout cap, 2,000 ms total decision deadline). Stop immediately after the calls; do not apply either root action, continue a game, record action identity/score, or analyze playing quality.

Record external elapsed time and native fields: effective cap, root movegen latency/interruption, native search latency, cap-meter latency, cap hit, full/fallback trial counts, and deadline overrun. Also count legal roots after timing as a position-complexity descriptor. Report per-root rows and latency distribution; no outcome claims. Keep the cap and rules unchanged. Freeze exact source/build/data/registry/environment before invocation.

Fresh seeds: **20303718–20303729**, one seed per root, reserved before invocation and all marked one-shot retired before the first. Diagnostic ends after this block; any further work needs new registration and seeds.
