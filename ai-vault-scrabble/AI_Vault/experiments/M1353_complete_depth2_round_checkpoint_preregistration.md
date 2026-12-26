# M1353 preregistration — checkpoint complete depth-2 rounds

## Question and scope

When the M1350 EX-182 depth-2 decision cap interrupts an all-root round, does retaining only the last fully completed all-root depth-2 round change root choice and improve independent terminal match points? Test `equity_score_union` and `equity4_score8_capfill` separately, with their existing support, order, independent RNG stream, value function, score guard, tie semantics, and clocks unchanged. This is a frozen-position development diagnostic only; it is not a Macondo strength panel and cannot promote a default.

## Public-root cohort

Use only independently audited M1350 main control/treatment turn telemetry. Within each game, map `depth2_decision_budget_records` to `search` turn events by a monotone minimum-absolute-difference alignment of record `decision_ms` to event `search_native_call_ms`. Retain exact `cap_hit=true` records only. For each mode, select one public root per M1350 seed cluster by the lowest SHA-256 of `(mode, seed, game_index, turn_index)`, then take the first 16 clusters in ascending hash order. Abort a mode if fewer than 12 distinct cap-hit clusters can be mapped. Root selection uses no outcomes or terminal reference values.

## Current and candidate calls

For each selected root, run the current allocator and an opt-in completed-round checkpoint selector on the same public view. Keep all root support and settings from its source M1350 arm: depth 2, 12×8/1,200 ms for union or its source capfill support/trials/1,200 ms; 2,000 ms total decision limit; same score objective and legacy transition. Initialize both calls with identical deterministic per-root RNG state. Counterbalance execution order by root hash. The candidate commits selection sums/counts only after every root in a round completed a full depth-2 value; it discards the incomplete round's selection contribution while preserving actual work counters and consumed RNG. Depth-1 timeout fallback values never enter checkpointed depth-2 means. If there is no complete round, use the existing legal equity fallback.

## Correctness and evidence

Add deterministic native helper tests for completion after every root in a round, interruption at each partial prefix, and depth-1 fallback exclusion. When all scheduled rounds complete, require exact current/candidate action and value parity. On live capped roots, record action identity, wall and CPU, scheduled calls, completed depth-2 calls, fallback calls, actual per-root visits, and committed all-root rounds. Compare same per-decision caps and identical support; do not compare different modes as if they had equal work.

For every changed root, use six fresh paired physical rack/bag worlds, common across both actions, and the frozen M1328 Macondo Zig v1.0.8 terminal continuation. Keep identical actions at exact zero delta and include all selected roots in root-cluster analysis. Report paired terminal match points as primary, spread as secondary, and bootstrap uncertainty by M1350 seed cluster.

Advance to an opt-in implementation/external validation only if at least three roots change and one mode has positive all-root paired terminal match-point mean with a 95% seed-cluster bootstrap lower bound above zero. Otherwise close without an external panel, default change, or M1350 gate change. The diagnostic cannot establish competitive strength. No official match seeds are invoked.
