# M752: expose hardware-matched workers in native parallel rollouts

**Primary mechanism:** runtime parallelism / established-method integration. **Status:** preregister before implementation.

## Evidence and hypothesis

M751 measured the current Mitsake default at one serial worker and Macondo v0.13.9 SIMMING at a source-configured `runtime.NumCPU()` (16 on this host). Source inspection also found Mitsake's optional native parallel-rollout branch hard-codes `worker_count = 4`. Macondo Simmer uses one simulation worker per configured runtime CPU; MAGPIE exposes intra-game parallelism (`-mtmode igp`) that assigns the configured threads to one move.

**Hypothesis:** allowing Mitsake's optional fixed-budget parallel-rollout branch to use a preregistered worker count up to available host parallelism will increase completed trials per wall second while preserving legal moves and effectively the same aggregate action ranking. It closes a measured worker-count ceiling and enables a fair same-worker exploratory comparison. It does not predict that speed alone improves game strength.

## Frozen experiment

- Baseline: existing `search_parallel_rollouts=True`, `parallel_root_policy="legacy_fixed"`, frozen EX-182 geometry 12 candidates × 8 trials, four native workers.
- Treatment: identical code/configuration/data/seeds with 16 native workers (host `available_parallelism` at reservation time); the change remains opt-in and must not change standard SearchAgent defaults.
- Inputs: four fresh local NWL23 public positions, each from a deterministic game with a fixed small number of legal Greedy plies. Each position runs both arms with identical sampling seed and root candidates.
- Primary metrics: legal-action agreement, candidate-value/action-rank parity, completed full/fallback trials, full decision wall and CPU, worker jobs, root-movegen time, and memory.
- Predicted result: treatment uses 16 workers, is at least 1.5× faster on the fixed search workload, has no illegal action or incomplete-job loss, and chooses the same top action on at least 3/4 positions. This is an engineering feasibility threshold, not a strength criterion.
- Falsification: less than 1.5× median speedup, any invalid action, missing/duplicated trial job, or top-action agreement below 3/4. A slower but correct result falsifies the speed mechanism under this workload and keeps the four-worker implementation.
- Budget: four local roots, one paired run per arm. Hard runtime 240 s per root and 1,200 s aggregate. Local frames are one-shot and retired after invocation. No official Macondo match seed is involved.
- Controls: record Rust/Python source hashes, binary build, OS/CPU count, data hashes, actual configured worker count, affinity, and all outcomes before analysis. Do not change candidate width, trial count, root policy, allocator, clock cap, or evaluation utility.

## Promotion boundary

Passing M752 validates throughput and worker-pool parity only. It does not change champion defaults and does not establish competitive strength or efficiency. If it passes, use this worker-matched treatment in a separately preregistered, seat-swapped exploratory SIMMING screen with fresh official Macondo seeds and per-game fault containment. If it fails, diagnose overhead/scheduling before any strength run.

## Provenance

- Macondo v0.13.9: `montecarlo/montecarlo.go` initializes threads from `runtime.NumCPU()` and exposes `SetThreads`.
- MAGPIE pin `39ac9b1bb0818aa910f2323bdcfbead1b8607223`: README execution modes document intra-game parallelism; no source imported.
- M751 result and code: `M-751_timing_disposition.md`, `M-751_timing_results.json`, `mitsake/scripts/m751_shared_position_timing.py`.
