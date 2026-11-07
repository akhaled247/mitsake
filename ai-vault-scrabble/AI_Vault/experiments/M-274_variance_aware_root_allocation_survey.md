# M-274 survey — variance-aware root allocation over draw-conditioned racks

Date: 2026-11-03. Rung 13 remains blocked. EX-259 produced a promising but unresolved treatment-control point difference, so the next exploration tests whether limited rollout work is being allocated poorly across candidate moves.

## EX-259 evidence and motivation

The corrected draw-conditioned model passed its particle-completion gate and its 20-game treatment mean was −12.5, versus −68.0 for the uniform-rack control. The treatment-minus-control difference was +55.5 points, with an approximate Welch 95% CI of −0.4 to +111.4. The interval crosses zero, and neither arm clears the rung. The treatment still used about 7,056ms per decision with a 6,000ms cap and hit its effective cap on 71.9% of decisions. The next package should preserve the promising belief model while testing a different search mechanism, not change the EX-222 likelihood or tune posterior parameters.

## External mechanism

Audibert, Munos, and Szepesvári's primary paper on UCB-V incorporates an empirical reward-variance estimate into each arm's upper-confidence index. Their analysis notes that variance estimates can improve allocation when suboptimal arms have low variance, relative to methods that rely only on a common uncertainty term ([*Exploration–exploitation trade-off using variance estimates in multi-armed bandits*, Theoretical Computer Science 410 (2009), DOI 10.1016/j.tcs.2009.01.016](https://sites.ualberta.ca/~szepesva/papers/ucbtuned-journal.pdf)).

## Scrabble transfer

Each candidate move at the root is an arm; one depth-2 rollout is an observation. Draw-conditioned opponent racks produce different outcome distributions by candidate. Some moves may have low-variance outcomes while others have a large tail from opponent bingos or premium-square replies. A variance-aware allocator may spend fewer of the fixed rollout trials on stable, clearly inferior moves and more on uncertain candidates whose tail risk could change the root choice.

EX-228/229 already tested PUCT root allocation and exposed a budget-accounting defect before the corrected version's ambiguous result. UCB-V is a distinct allocation rule: it uses empirical variance rather than the equity prior and PUCT exploration term. The registered package carries the corrected EX-259 rack model as fixed background and compares UCB-V (`ucbv_root`) against fixed-budget round-robin allocation (`uniform_total`) with the same rack model, candidate cap, rollout count, and decision cap. That matched control isolates the allocation change while retaining the candidate-belief signal that motivated it.

## Implementation and safeguards

Preregister one primary intervention: UCB-V allocation over at most 12 root candidates using 48 total depth-2 trials. Reserve two initial observations per candidate (or distribute evenly if there are fewer); assign remaining trials one at a time to the highest UCB-V index. Normalize only the allocator's reward input by clipping raw trial utility to `[-512, 512]` and mapping to `[0,1]`; root selection still uses the existing raw mean trial value. Use the fixed UCB-V form `mean + sqrt(2 * sample_variance * ln(T) / n) + 3 * ln(T) / n` for bounded unit-range rewards, with no panel-driven tuning. Make candidate truncation and the total 48-visit limit explicit and assert them in Rust tests. The `uniform_total` control assigns the same budget evenly in stable round-robin order.

Both arms keep the EX-259 draw-conditioned rack proposal, its fixed EX-222 action likelihood and 3,500ms inference ceiling, Rust depth 2, 6,000ms total decision allowance (5,000ms configured rollout cap), exact-endgame threshold 6, max-score replies, legacy utility/transition, `equity_score_union`, and the score-sacrifice guard. Record actual compute and cap hits; the configured and measured decision times must be reported separately. Full-particle fidelity remains at least 90%, with exact tile conservation and zero invalid transitions. No claim will be made that the UCB-V theoretical regret guarantee applies to correlated, nonstationary Scrabble rollouts; this is a transfer hypothesis.

## Decision gates

Run treatment and matched-control five-game screens serially on the registered blocks. Stop on correctness/fidelity failure, treatment mean spread at most −40, or score rate at most .15. If treatment is not crushed and control completes, continue both arms to their registered 20-game discovery confirms within the combined four-hour cap. Compare treatment-minus-control spread with an approximate Welch 95% CI, report each arm's mean/CI and score rate, and replay all completed games. Exploration remains discovery evidence only. Any official rung-13 attempt must be separately preregistered on fresh seeds using the frozen EX-182 court and its significant-win bar.

## Provenance

UCB-V is implemented independently from the algorithm described by Audibert et al. No source code or data tables are copied. The proposed reward normalization, candidate cap, and Scrabble integration are this experiment's design choices, not claims from the paper.
