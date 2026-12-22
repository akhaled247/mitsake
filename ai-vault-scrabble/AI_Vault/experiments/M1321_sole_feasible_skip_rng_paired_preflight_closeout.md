# M1321 sole-feasible skip paired RNG preflight closeout

**Verdict: paired contract passed; continue with opt-in only.** The preflight does not establish game-total time savings, strength gain, or default adoption.

Sixteen fresh NWL23 public roots were captured with the exact SearchAgent RNG state immediately before the baseline action. Static rank one was the sole score-feasible candidate on 11/16 roots. Eight baseline/candidate pairs per root (128 paired decisions) started from identical public and RNG states, with arm order randomized within each pair.

All 128 pairs had identical chosen moves, post-call RNG states, and deadline-overrun status. The baseline completed 24 reply simulations on every call. On the 11 sole-feasible roots, the opt-in candidate completed zero simulations; on the five other roots it completed all 24. No call exceeded the 2,000ms cap. Mean decision time on these frozen roots was 116.00ms baseline and 33.81ms candidate (paired mean difference -82.19ms). This small, repeated same-cohort result is descriptive and is not a strength or inferential speed claim.

The candidate remains explicitly opt-in (`skip_sole_feasible_guarded_rollout=False` by default). Exact RNG equality was verified in the observed completed-call matrix, including the configured deadline, but the 500ms slack condition is not a formal bound on every possible baseline partial search. A fresh fair-clock full-game comparison must measure game-total thinking time and check competitive outcomes before any default change.

Reproduction: `mitsake/scripts/m1321_sole_feasible_skip_rng_paired_preflight.py`; frozen source/binary metadata and all paired root records are in the linked M1321 freeze, roots, progress and results artifacts.

Correctness gates: full Rust suite passed (**178 passed, 4 ignored**). Focused native Python surface tests passed (**23 passed** across agents, equity-lead-floor and native common-rack tests). The full native-enabled pytest gate stopped during collection on the same **16 missing `scipy`/`psutil` imports** in current and frozen-HEAD worktrees; no candidate-caused collection failure. The temporary baseline worktree was removed. Candidate remains opt-in pending a separate fresh-seed fair-clock full-game comparison.
