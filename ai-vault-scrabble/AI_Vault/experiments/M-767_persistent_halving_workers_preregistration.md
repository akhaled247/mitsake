# M767 preregistration: persistent workers for paired sequential halving

**Primary family:** Runtime, correctness, and measurement infrastructure. **Strength claim:** none.

## Motivation and hypothesis

M766 found that paired/uniform summed root-task elapsed was 0.976, while decision wall was 1.086 and process CPU was 1.307 geometrically. The per-root costly-survivor explanation was not supported. Source inspection shows the paired allocator calls `run_parallel_legacy_jobs` and creates/joins a fresh scoped set of up to 16 threads in each of its four elimination rounds; uniform fixed-12 dispatch creates one worker set for its single batch.

Hypothesis: repeated worker startup and stage synchronization account for part of paired halving's excess wall/CPU. A persistent scoped worker set reused across rounds will reduce cost while preserving identical jobs, staged survivor decisions, visit counts, full/fallback accounting, and selected action. Falsifier: the implementation cannot preserve deterministic result/action parity, or the paired-treatment latency reduction fails the registered practical and consistency gates.

## Treatment and comparison

Control is current `parallel_paired_sequential_halving` with per-round thread spawning. Treatment adds an opt-in persistent-worker execution path for that same allocator. Keep 16 workers, 12 ordered roots, schedule multiset `[2,2,2,2,2,2,6,6,6,14,26,26]`, 96 full evaluations, depth 2, identical sampling seeds, and 6000 ms cap. No evaluation, candidate, sampling, utility, or allocation rule changes.

Use 24 deterministic NWL23 legal-policy trajectories with seeds 970000-970023, snapshot ply 20. Retain missing positions and invalid cells; do not replace. Per position, run two paired blocks. One block orders control/treatment, the other treatment/control; reverse which block comes first on alternating seed indices. Use the same explicit agent seed for matching control/treatment calls within each block. Warm only on seeds 969998-969999.

## Integrity and metrics

Require legal moves, matching ordered root IDs, identical selected move IDs, the exact 12-root visit multiset in both arms, 96 full evaluations, zero fallback/cap, and 16-worker accounting for every call. Retain invalid cells and count them against the feasibility minimum; require at least 16 valid positions.

Primary metrics are within-position geometric mean treatment/control decision wall and process CPU ratios, formed from each arm's two-call position mean. Practical success requires both ratios at most 0.95 and treatment faster in at least 15 of 24 valid positions for each metric. Report per-position ratios and order effects. This is a diagnostic engineering gate, not competitive-strength evidence.

If the gate passes, keep the persistent path opt-in and preregister a separate competitive comparison before any use in a strength package. If it fails, preserve the result and do not retry with different thresholds on these states. No champion/default change follows M767.

## Reproduction and freeze

Freeze runner, implementation, tests, native binary, and NWL23 hashes before seed invocation. Save raw per-call telemetry and aggregate under `M-767_measurements.json`; include the source freeze and sampler preflight. Reproduction command will be recorded in the disposition. No Macondo official seeds are reserved or used.
