# M1371 preregistration — current champion vs Macondo v1.0.8 `go auto`

**Question:** Does the unchanged current Mitsake champion clear the pinned Macondo Zig v1.0.8 SIU `go auto` configuration under matched 2,000 ms actor clocks? This is the repo's accessible, directly clock-bounded serious-opponent path. It is not labeled as the automatic API's `SIMMING_BOT` rung.

## Frozen arms and conditions

- Mitsake: current champion, Rust, 6 candidates × 4 trials, legacy utility, max-score reply, score guard and exact endgame enabled, one worker, 2,000 ms decision deadline, 20 ms reserve, cooperative move generation.
- Macondo: pinned local Zig v1.0.8, local NWL23/English/default local model assets, SIU `go auto movetime 2000`, one search thread and one ONNX thread.
- Same Windows host, lexicon, standard board and WESPA-double finish; one fresh seed cluster appears twice with seats swapped. Record every turn and per-side game-total decision wall. Strict per-decision audit limit 2,050 ms.
- Smoke: seed 20303127, one cluster/two games, blind integrity/configuration/clock audit only. Main: 20 fresh clusters, seeds 20303128–20303147, 40 games.

## Analysis gate

Clear only if Mitsake mean spread is at least +8 points and the paired seed-cluster bootstrap 95% lower bound is >0. Bootstrap 20,000 resamples with seed 13710001. W/D/L, spread uncertainty, game-total thinking time, maximum decision wall, workers and model configuration are required reports. Any illegality, configuration mismatch, incomplete output, or decision >2,050 ms stops outcome analysis. No champion default change follows.

Reserve both exact seed blocks before smoke invocation. Mark each block `INVOKED_RETIRED` immediately before its first game; consume only after both seat-swapped games, independent audit, and summary succeed. Main stays reserved until smoke and freeze pass. NWL23 remains local.
