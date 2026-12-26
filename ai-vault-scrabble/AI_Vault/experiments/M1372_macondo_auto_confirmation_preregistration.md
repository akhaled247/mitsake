# M1372 preregistration — independent win-rate confirmation vs Macondo `go auto`

M1371's unchanged champion scored 23–0–17, but its 20-cluster spread interval was wide. This is a fresh confirmation against the same literal opponent configuration, not a SIMMING_BOT rung claim.

## Frozen conditions

- Mitsake current champion: Rust, 6 candidates × 4 trials, legacy utility, max-score reply, score guard, exact endgame, one worker, 2,000 ms decision deadline, 20 ms reserve, cooperative move generation.
- Opponent: local Macondo Zig v1.0.8 SIU `go auto movetime 2000`, local NWL23/English/model assets, one search and one ONNX worker.
- Same Windows host, rules, lexicon, 2,000 ms actor cap, and 2,050 ms strict audit ceiling. Each fresh cluster is played twice with seats swapped. Record all decision walls and game totals.
- Smoke seed 20303148: one cluster/two games, blind integrity only. Main seeds 20303149–20303379: 231 clusters/462 games.

## Registered analysis

Primary signal is paired seed-cluster match points (win=1, draw=0.5, loss=0). Clear only if the mean exceeds 0.5 and the two-sided 95% paired-cluster bootstrap lower bound is >0.5. The supporting spread bar is mean spread >=+8 and its cluster-bootstrap lower bound >0. Use 20,000 shared-cluster resamples with seed 13720001. Report W/D/L, both intervals, and per-side game-total thinking time.

The 231-cluster size is fixed from M1371's observed 0.575 match-point rate and 0.406 cluster SD, giving approximately 80% normal-approximation power for a true 0.575 rate against 0.5 with a two-sided 95% interval. It does not alter any M1371 criterion or claim.

Any replay/configuration/clock failure stops outcome analysis. No champion default change follows. Reserve seeds before smoke invocation; invoke each block once; consume only after both seat-swapped games, audit, and summary succeed. NWL23 remains local.
