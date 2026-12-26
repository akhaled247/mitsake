# M1371 results — champion vs Macondo v1.0.8 `go auto`

The independent blind audit passed on all 40 games and 970 decisions. No decision exceeded 2,050 ms; all rules, seat swaps, racks, and legal move replays passed.

| W-D-L | Mean spread | 20-cluster bootstrap 95% CI | Registered clear bar |
|---:|---:|---:|---|
| 23-0-17 | +23.225 | [-16.725, +62.650] | Not cleared |

The fixed gate required mean spread >=+8 and the seed-cluster 95% lower bound >0. The point estimate passed, but the lower bound did not. The panel therefore gives a positive, imprecise signal and no rung-clear claim.

Actual thinking time across 40 games was 33,138.0 ms for Mitsake (828.5 ms/game; max 868.8 ms/decision) and 849,550.4 ms for Macondo (21,238.8 ms/game; max 2,007.7 ms/decision). Both had one worker and the same 2,000 ms decision cap. This comparison is fair-clock, but Macondo used much more of its per-turn allowance in aggregate.

Opponent identity is pinned Macondo Zig v1.0.8 SIU `go auto` with local `macondo-tf`; this is not the `automatic.GameRunner` `SIMMING_BOT` configuration. Evidence: `M1371_summary.json`, `M1371_main_audit.json`, `M1371_source_freeze.json`, and raw panel/turn/progress files.
