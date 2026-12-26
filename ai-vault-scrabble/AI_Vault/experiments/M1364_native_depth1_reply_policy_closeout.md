# M1364 closeout — native T=6 reply transfer did not pass action screen

**Disposition: close before terminal evaluation; no strength inference.** The native full-support T=6 softmax path was legal and completed all 24 trials on 20 fresh public roots. It changed 2/20 choices, below the preregistered 4/20 advancement gate. No changed action was evaluated on terminal worlds; no match seeds or outcomes were used.

| Arm | Median wall | p95 wall | Max wall | Incomplete/illegal/over-cap |
|---|---:|---:|---:|---:|
| Native max-score 6x4 | 57.95 ms | 180.61 ms | 268.25 ms | 0/20 |
| Native T=6 softmax 6x4 | 61.02 ms | 154.36 ms | 252.71 ms | 0/20 |

The two changed roots were 13640105 and 13640113. The point estimates show feasible runtime on this small cohort, not value; the registered mechanism gate failed, so terminal evaluation did not run. No default or champion inference follows.

The implementation kept the independent opponent-rack stream unchanged and used a separate deterministic softmax seed derived from public root state, candidate index and trial index. Activation smoke and all screen calls returned legal roots and 24 trials. The candidate path is removed after this failed route; evidence and runner are retained for reproducibility.

Evidence: `M1364_native_depth1_reply_policy_screen.json`, smoke, remaining-root artifact, preregistration, `mitsake/scripts/m1364_native_depth1_reply_policy_screen.py`, and frozen source/native hashes in the summary JSON.
