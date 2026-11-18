# M639 pre-collection control-batch amendment

**Date:** 2026-11-15. **Timing:** before implementation freeze and before either M639 arm or any M639 outcome was collected or viewed.

Source inspection showed that the existing `observed_play_softmax_budgeted_posterior` control uses batch size 1, whereas the M638 fixed T3 comparator used a single 64-particle batch with deadline-aware batching. The registered M639 protocol requires identical 64-particle batch behavior in both arms, so using that existing model name as control would violate the preregistered compute/proposal match.

Amend only the control implementation identifier: use the existing `observed_play_softmax_native_budgeted_posterior` as fixed-T3 control (64-particle batch, 500ms cap, deadline-aware), paired with the new `observed_play_softmax_phase_budgeted_posterior` treatment. Both use the same normalized softmax path, particle budget, batch size, deterministic seed derivation, inference deadline, and search. Treatment differs only by the frozen phase temperature schedule. The amendment changes no seeds, metric, effect threshold, compute gate, or collection rule. No M639 data were collected or inspected.

Freeze this amendment together with the preregistration and source before either arm starts.
