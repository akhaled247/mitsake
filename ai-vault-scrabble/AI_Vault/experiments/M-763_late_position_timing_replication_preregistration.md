# M763 preregistration: repeated late-position allocator timing

**Status:** preregistered before implementation or measurement. No Macondo seeds are consumed; this is a performance replication, not a strength test.

## Question

M760 found higher whole-game CPU and decision wall for paired allocation. M761 found paired faster on 39 opening positions. M762 measured paired/uniform geometric wall ratios of 1.050 at ply 10 and 1.075 at ply 20, with late CPU ratio 1.157, but opening results varied between samples. M763 tests whether the late-position CPU/wall cost replicates when the same states are measured twice with opposite arm order.

Hypothesis: on fixed ply-20 states, paired allocation consumes more process CPU and wall time than uniform allocation, and the direction persists across both counterbalanced repetitions. This would support an input-dependent allocator cost; failure to replicate leaves M760's time difference unexplained.

## Frozen procedure

Generate 24 NWL23 trajectories with `Game.new(seed=930000..930023)` using M762's deterministic legal policy (maximum immediate score, stable candidate-ID tie-break). Capture state at ply 20; preserve missing or ended trajectories without replacement. Run both allocators twice on independently restored copies of each exact state. In repetition one use uniform then paired; in repetition two use paired then uniform. Use identical search seed within each pair, 16 workers, the same first 12 `equity_score_union` roots, 96 full depth-2 evaluations, score/max-score legacy transition, spread objective, and 6000 ms cap. Warm runtime with separate non-study seeds.

Require at least 16 valid states. For each state, compute the geometric mean of its two paired/uniform wall ratios and separately CPU ratios. Primary outcome: across-state geometric mean of state-level CPU ratios; secondary: same for wall, median, fraction above 1, repetition agreement, and all per-state values. Report descriptive intervals only, no significance or strength inference.

## Integrity and decision rule

Each repetition requires identical ordered root IDs (12), 96 completed full evaluations per arm, no fallback/cap, correct root visit schedules, 16 worker counters summing to 96, and legal moves. A state with any failed repetition is invalid and retained with its failure reason. If fewer than 16 valid states remain, report feasibility failure without expanding the sample.

Support the late-cost hypothesis only if both CPU and wall state-level geometric ratios exceed 1 and at least 60% of valid states favor uniform. If CPU rises but wall does not, classify as resource cost without user-visible latency evidence. If neither replicates, do not build a cost-aware allocator based on M762 alone. No production/default change or competitive claim follows.

## Reproduction

Freeze script, native extension, engine sources, lexicon, host and this preregistration in `M-763_source_freeze.json`; run `mitsake/.venv/Scripts/python.exe mitsake/scripts/m763_late_timing.py --out ai-vault-scrabble/AI_Vault/experiments/M-763_measurements.json`.
