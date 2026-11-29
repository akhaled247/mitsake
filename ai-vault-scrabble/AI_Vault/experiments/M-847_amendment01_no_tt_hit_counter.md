# M847 amendment 01: use node count rather than intrusive TT-hit instrumentation

Recorded before implementation and before cohort capture. The M847 preregistration asked for a per-state flag indicating whether a canonical key merged a prior search entry. The current exact solver exposes total visited nodes but no TT-hit counter. Adding a counter through recursive alpha-beta calls would change the instrumented search path and is unnecessary to test the predicted mechanism.

Keep the frozen primary measurements unchanged: exact value/action parity, per-state node counts, and paired process CPU. Record whether the *root board* equals its own transpose as a descriptive descriptor. Remove only the per-state TT-hit flag; any within-tree cache benefit is measured by node reduction. Do not treat canonical equality of the root and its transpose as evidence that internal hits occurred. No other cohort, gate, or resource criterion changes.
