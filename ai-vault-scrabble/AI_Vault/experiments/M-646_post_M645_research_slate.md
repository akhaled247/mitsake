# M646 research slate after M645

**Date:** 2026-11-15. M643 root-candidate family streak is 1; M644/M645 are infrastructure-only and do not affect the streak. Compare distinct families before the next test.

| Candidate | Family | Evidence and mechanism | Information / strength impact | Cost and uncertainty |
|---|---|---|---|---|
| A. Paired shortlist value comparison using exact cancellation of the common full-action reference | Root candidate generation/action support | M643's registered paired regret difference algebraically equals control-best minus treatment-best. Both absolute comparative guardrails also cancel the common reference. Evaluate only the union of control/treatment actions with the same common eight rack worlds. | High information about the unchanged M643 mechanism; diagnostic signal could justify a fresh competitive screen. | Low-to-medium compute (at most 8,192 reply evaluations for 64 states); low statistical uncertainty remains governed by 64 game clusters. |
| B. Adaptive paired-world best-arm identification over root actions | Compute allocation, sampling, and metareasoning | Use shared worlds and sequential confidence bounds to allocate more replies only to actions whose value intervals overlap the current best. | High potential; can reduce action-world evaluations and directly test uncertainty allocation. | Medium-to-high implementation cost; finite-world bounds and optional stopping need careful calibration; high uncertainty. |
| C. Fused native reply batch with incremental cross-mask updates | Runtime, correctness, and measurement infrastructure | Move root-action/world loops below the Python bridge and reuse base cross masks with the existing native incremental updater. | Potentially large future throughput gain and reusable runtime component; does not itself adjudicate candidate quality. | High implementation cost; medium-to-high correctness risk across placements, blanks, and cross-word constraints. |

## Sequential perspective notes

- **First-principles theorist:** The full-action optimum is a common additive term in both regrets. It is mathematically unnecessary for the registered paired difference and its comparative harm guardrail.
- **Adversarial critic:** The cancellation is valid only if both arms use the exact same state, rack worlds, utility, and action value estimates; freeze and verify all four. Never compare independently sampled world panels.
- **Cross-domain researcher:** Paired common-random-number comparisons are standard variance reduction. Here the shared reference cancels exactly, producing a direct paired contrast rather than a noisy full-regret reconstruction.
- **Algorithm inventor:** Prefer A now because it preserves the original treatment, primary endpoint, bootstrap unit, and thresholds while removing the dominant full-action oracle work. Keep B as a future follow-up if reply sampling remains expensive.
- **Experimental scientist:** Compute each distinct action in the union once per world; treatment and control reuse those cached values. Bootstrap treatment-minus-control by whole game, with no interim looks.
- **Performance engineer:** The shortlist union is at most 16 actions because treatment protects eight of the control's twelve; at eight worlds and 64 states the hard upper bound is 8,192 reply evaluations, versus 516,016 in M643.

**Selection:** A, preregistered as M646 on fresh local seeds. The family streak becomes 2 after M646; the next substantive hypothesis must use a different family or document an allowed exception. M643 and M645 partial outcomes remain unanalyzed for action quality.
