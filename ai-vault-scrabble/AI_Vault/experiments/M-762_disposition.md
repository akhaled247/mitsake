# M762 disposition: phase-stratified allocator latency

## Result

The frozen procedure captured 119 states from 40 deterministic NWL23 trajectories: 40 opening, 40 at ply 10, and 39 at ply 20. One trajectory ended before ply 20; its missing state was retained in the manifest and not replaced. All 119 matched allocator pairs passed the root/work/worker/legal-move gates.

| Phase | Valid pairs | Paired/uniform geometric wall ratio | Median wall ratio | Paired faster (wall) | Geometric CPU ratio | Paired faster (CPU) |
|---|---:|---:|---:|---:|---:|---:|
| Opening | 40 | 1.017 | 0.975 | 23/40 | 0.942 | 21/40 |
| Midgame (ply 10) | 40 | 1.050 | 1.070 | 13/40 | 0.911 | 26/40 |
| Late game (ply 20) | 39 | 1.075 | 1.027 | 11/39 | 1.157 | 15/39 |

The preregistered opening-faster/late-slower crossover was **not met** because opening geometric wall ratio was slightly above 1. The midgame and late-game wall ratios were above 1, and late-game CPU was 15.7% higher for paired on a geometric-mean basis. Those phase patterns are descriptive, with no confirmatory inference.

M761's independent opening sample had paired geometric wall and CPU ratios 0.934 and 0.903, respectively, in contrast with M762's 1.017 and 0.942. Opening latency is therefore sample-sensitive at this size. M762 does suggest a later-position cost, especially in CPU, but does not establish that phase caused M760's whole-game slowdown. No strength, efficiency, promotion, or default claim follows.

## Interpretation and next experiment

The evidence now separates into three findings: M760's complete games were slower with paired allocation; M761's 39 matched opening positions were faster; M762's 79 matched mid/late positions had higher paired wall ratios, with higher late CPU. A focused late-state replication with repeated, reversed-order timings is the next step. It will estimate whether the late CPU increase survives timing noise and arm-order effects before attempting a cost-aware allocator.

## Integrity and reproduction

The audit required the same 12 ordered root IDs, 96 full evaluations per arm, no fallback/cap, frozen visit schedules, and 16 worker counters. All 119 pairs passed. Source and native hashes are in `M-762_source_freeze.json`; raw state availability, missing-state reason, and per-arm timing are in `M-762_measurements.json`.

Run: `mitsake/.venv/Scripts/python.exe mitsake/scripts/m762_phase_latency.py --out ai-vault-scrabble/AI_Vault/experiments/M-762_measurements.json`.
