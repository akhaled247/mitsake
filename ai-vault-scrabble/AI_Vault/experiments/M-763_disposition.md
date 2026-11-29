# M763 disposition: repeated late-position timing replication

## Result

All 24 preregistered ply-20 states were captured; both counterbalanced repetitions per state passed equal-root/equal-work checks. The paired/uniform state-level geometric mean was 1.030 for wall and 0.905 for process CPU. Median ratios were 1.005 wall and 1.005 CPU. Paired was slower in 13/24 states by wall and 12/24 by CPU. The registered rule required both geometric ratios above 1 and at least 60% of states favoring uniform; it was not met. The proposed late allocator-cost increase did not replicate consistently.

Arm order changed the CPU estimate: geometric CPU ratio was 1.012 when uniform ran first and 0.810 when paired ran first; wall ratios were 1.034 and 1.026. Per-decision CPU deltas are quantized in 31.25 ms steps on this host, large relative to single-decision CPU times. Treat state-level CPU ratios as low precision. The wall result is near parity and variable across states.

M762's phase pattern remains unresolved: paired wall ratios were higher in mid/late phases, but M763's repeated late-state wall ratio averaged only +3.0%, with 13/24 states slower. No strength claim, general efficiency claim, promotion, or default change is justified.

## Next step

M764 repeats the late-state diagnostic with 8-decision timing blocks per arm and reversed block order. Aggregating CPU over blocks addresses the host clock's coarse per-decision CPU resolution; repeated blocks also reduce timing noise. If block-level CPU and wall remain near parity, stop attributing M760's full-game slowdown to intrinsic allocator cost and investigate decision-path/game-trajectory costs instead.

## Reproduction

Preregistration `M-763_late_position_timing_replication_preregistration.md`; runner `mitsake/scripts/m763_late_timing.py`; results `M-763_measurements.json`; source freeze `M-763_source_freeze.json`.
