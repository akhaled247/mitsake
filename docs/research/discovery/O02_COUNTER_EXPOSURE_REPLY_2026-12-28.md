# O02 counter-exposure opponent reply reranking: partial 60-cluster panel and stop

**Status: STOPPED at 60/160 predeclared clusters on predeclared gate failure
(clean clocks); route closed for external advancement. No official seeds,
promotion, or default change.**

## Mechanism freeze and tests
Opt-in default-off `SearchAgent(reply_counter_exposure=True)` / native Rust
depth-1 policy, preregistered in
`docs/research/discovery/O02_COUNTER_EXPOSURE_REPLY_PREREG_2026-12-28.md`.
Root shortlist (6 equity), legacy root utility, guard, exact endgame, trials=4
and uniform opponent-rack sampling stay fixed. Per trial (bag>=20), top-4
static-equity opponent replies are reranked by
`static_equity - mean(max counter raw score)` using 2 common 7-tile counter
racks sampled from the opponent information pool
`total - board_after_root_move - opponent_rack`, via an internal deterministic
public-info stream that does not consume root RNG and never reads private
leave/refill. Telemetry records reply/root switches, racks, timings, fallback.

Focused tests `mitsake/tests/test_rust_counter_exposure_reply.py` passed 5/5
on fresh test seeds `1001000521-1001000524`: default-off/validation,
default-off parity/determinism, bag<20 parity, deadline fallback, and
private-rack partition invariance at identical opponent information. Related
suites (`test_agents`, `test_bench_external`, `test_rust_learned_guard`,
`test_rust_deep_rollout`, `test_m1124_depth1_native_common_racks`) passed 56/56.

## Panel execution and stopping rule
Protocol P panel planned **160 swapped-seat clusters** (`1002000001-1002000160`,
checked collision-free), matched 5,000 ms decision/SIU clocks, `macondo-zig-auto`
v1.0.8+NWL23, pooled cluster bootstrap 95% CI, predeclared 80%-power MDE
**0.0974 MP** at SD 0.44. Safe batches of 4 clusters (8 games per arm) completed
clusters `1002000001-1002000060` (**60 clusters, 120 games per arm**) with
0.0 ms candidate fallback; raw results in
`docs/research/discovery/O02_COUNTER_EXPOSURE_PARTIAL_60_2026-12-28.json`.

The predeclared panel gate required clean clocks (max decision deadline
overrun <=1 ms). At 60 clusters, **control arm** game seed `1002000053`
index 0 recorded **2.456 ms** deadline overrun (also control seed `1002000014`
index 2: 0.795 ms); candidate max overrun was 0.249 ms (seed `1002000014`
index 2). Because the panel-wide clock gate was already irreversibly violated,
execution stopped per the stop-on-gate-failure rule; remaining 100 clusters
were not run and no seeds were replaced or reused. Separately, eligible root
switches were **77/964 = 7.99%**, below the predeclared >=8% activation gate
(all-turn coverage 77/1445 = 5.33%; reply switches 13,596/23,120 = 58.81%).
The control-arm overrun is a pre-existing champion tail-clock event not caused
by the O02 policy, but the preregistered criterion was panel-wide and is
reported as a gate failure rather than waived post hoc.

## Measured table (partial 60 clusters, no strength claim)
| Metric | Control | Candidate | Paired delta (95% CI) |
|---|---:|---:|---:|
| Match points (mean) | 0.3625 | 0.3750 | +0.0125 `[-0.0583, +0.0792]` |
| Spread (mean) | -16.5417 | -14.6750 | +1.8667 `[-10.5417, +14.1083]` |
| Search ms per pair | 2,316 | 10,666 | ~4.6x |
| Decisions total | 1,454 | 1,445 | -- |
| Game wall s / arm (120 games) | 3,219.5 | 3,681.4 | -- |
| Active O02 decisions / root comparisons | -- | 964 | -- |
| Reply trials / switches | -- | 23,120 / 13,596 (58.81%) | -- |
| Root switches / eligible rate | -- | 77 / 7.99% (all turns 5.33%) | -- |
| Counter racks sampled | -- | 46,240 | -- |
| Nested elapsed ms total | -- | 572,332 | -- |
| Max overrun ms | **2.456** | 0.249 | -- |
| Fallbacks | 0 | 0 | -- |

Cluster SD 0.2701; SE 0.03487. The partial panel is underpowered relative to
the predeclared 160-cluster 0.0974 MP MDE and is not evidence of improvement.
Disposition: route closed for external advancement under O02's stop rule;
code/tests remain opt-in/default-off; no official seeds, no promotion, no
default change, no model/threshold tuning.
