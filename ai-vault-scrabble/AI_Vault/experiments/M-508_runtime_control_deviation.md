# M508 runtime-control deviation

The first execution with `M-508_implementation_freeze.json` exceeded the registered 300-second cap without producing the result artifact. The runner had no per-state checkpoint, and the live process remained active after the cap before it was terminated. The root cause was the distinct-world sampler's impossible support demand, as established by the later v2 partial artifact. No result values from that first attempt were written or analyzed.

Diagnostics on the frozen deterministic inputs showed public-state generation completed in 11.11 seconds and state 0's 8/512-world native evaluation completed in 1.435 seconds. The exact stall point in the original run was not recoverable because it emitted no progress log. These diagnostics do not open any M508 estimator outcome.

The v2 runner launched each public-state evaluation in a child process and atomically checkpointed completed rows. It completed nine states; worker 9 (seed 5071004, ply 18) ran until the remaining 203.390-second deadline, after 300.318 seconds overall. Root-cause inspection shows the worker was generating the reference worlds, not evaluating them. Its public unseen multiset contained eight tiles; after sampling seven for the hypothetical opponent rack, the residual pool contained one tile. The sampler demanded 512 distinct permutations, although only one order existed, so it looped indefinitely before the native evaluator call.

The nine completed native evaluations took 0.872-3.333 seconds except for one at 26.417 seconds. These are partial runtime diagnostics only; no pooled regret, reply-agreement, value-error, bootstrap, or strength statistics were computed. The partial artifact and original inputs are preserved.

The M508 sampling-support amendment changes cross-world sampling to independent permutations with replacement; tile draws remain without replacement within each world. All state seeds, plies, metrics, thresholds, and the 300-second cap remain fixed. The amended runner is frozen in `M-508_implementation_freeze_v3.json` before rerunning. This corrects an impossible support demand and is not competitive confirmation. M509 is retired without output because it inherited the same distinct-permutation assumption; its setup timeout is not algorithm evidence.


## M508 v3 invalidation and v4 design

M508 v3 completed but used the acting player's full rack, so no future root refill was sampled and its apparent zero error is tautological. It is invalid for estimator accuracy. M507 chronology was corrected to share a root-first refill realization across candidate replies. M508 v4 now applies a deterministic public Greedy root play and evaluates the post-play board/rack with fresh local seeds 5071200-5071207. Preserve v2/v3 artifacts without pooling or reuse.
