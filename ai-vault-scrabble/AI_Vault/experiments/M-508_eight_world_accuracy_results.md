# M508 eight-world accuracy/cost diagnostic

**Disposition: infeasible under the registered wall cap; no complete accuracy analysis.** No strength inference.

## Execution record

The initial runner exceeded 300 seconds without a manifest; no outcomes were written. The corrected v2 runner isolated states and checkpointed rows but still inherited an impossible distinct-permutation requirement.

The v2 runner completed 9 of 16 states, then worker 9 (seed 5071004, ply 18) timed out after 300.318 seconds overall. At that state, public unseen contained eight tiles; after sampling seven for the hypothetical opponent rack, one residual tile remained. The sampler attempted to generate 512 distinct orders from a support of size one and looped before the native evaluator was called. The supervisor killed the worker and retained the nine rows in `M-508_eight_world_accuracy_results.json`.

The registered cohort-completion gate failed. No pooled reply-agreement, regret, value-error, bootstrap, or accuracy-screen statistic was computed. The nine completed native calls took 0.872-3.333 seconds except for one at 26.417 seconds. These are partial cost observations only. No states were replaced, and no Macondo seeds or results were involved.

## Interpretation and next experiment

The v2 result exposes an impossible distinct-world demand, not a native tail-cost failure. It neither falsifies the information-set repair nor establishes the accuracy of the eight-world estimator.

The M508 sampling-support amendment samples worlds with replacement across Monte Carlo trials; tile draws remain without replacement inside each world. The amended runner v3 is frozen separately before repeating this deterministic local diagnostic. Preserve the v2 partial rows and do not compute pooled accuracy statistics from them. M509 is retired without output because it shares the same faulty unique-permutation assumption.

## M508 v3 invalidated (2026-11-13)

The v3 run completed all 16 states in 199.689 seconds but is invalid for the registered estimator question. It passed the acting player's full rack to the native response selector instead of applying a root play and passing the post-play remainder. As a result, the selector had no refill to sample: the 8-world and 512-world values were identical for every reply, producing 100% agreement and zero error/regret by construction. Do not treat those metrics as algorithm evidence. The v3 output remains preserved and unopened for any further analysis.

M507 root-refill chronology was also corrected: sample the root refill first in each shared world, then evaluate all candidate replies on that same rack. M508 v4 applies a public Greedy root play, uses its remaining rack and post-play board, and uses fresh seeds 5071200-5071207. See `M-508_root_action_fresh_cohort_amendment.md`. The v4 runner is frozen separately before execution.
