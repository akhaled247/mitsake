# M582 preregistration: recover legal root plays after cooperative empty-root cutoff

**Status:** preregistered before implementation. **Type:** opt-in correctness/feasibility screen; no strength claim.

## Hypothesis

When cooperative movegen interrupts before the native root generator finds any play, the native search returns `None` and SearchAgent uses its exchange/pass fallback despite legal plays existing. If the opt-in cooperative path detects `move is None` together with `movegen_deadline_interrupted`, it can regenerate the complete Python legal root set and return its highest static-equity play.

## Frozen treatment and states

- Use the exact eight M581 states and its baseline raw JSON. Do not change the 1 ms native cap or selection.
- Treatment-only code path: when (a) `search_cooperative_movegen_deadline` is enabled, (b) native returns no move, and (c) native reports a movegen deadline interruption, regenerate legal root plays in Python and choose the first move under the existing candidate-pool ranker. If no legal play exists, retain the existing exchange/pass fallback.
- Control arm is the frozen M581 behavior. Other search configuration remains 12 candidates, 8 trials, depth 2, 1 ms native cap, 6,000 ms total deadline, zero reserve, uniform opponent model.
- Verify returned action is legal and exactly matches the highest ranked move from the complete Python legal-root set whenever recovery fires. Record runtime; do not read or compare move outcomes.

## Gates and interpretation

Require all eight states, all control arm outputs to match the frozen M581 raw results, all treatment outputs legal, and every recovered state to return the independently ranked static-equity root. No more than 6,000 ms per decision. The targeted mechanism passes if it removes every M581 exchange/pass fallback on states with legal plays while preserving all unaffected play choices. Any mismatch or deadline failure blocks the change.

The implementation remains behind the existing cooperative opt-in flag, which defaults off. This screen does not test partial-but-nonempty root sets, ordinary clock prevalence, or playing strength and does not authorize promotion.

