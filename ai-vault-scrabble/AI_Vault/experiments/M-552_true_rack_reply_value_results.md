# M-552 results: posterior-guided moves vs exact-rack reply proxy

**Status: preregistered tactical gate failed.** Nine frozen M548 opened states were replayed with exact history parity (9/9). The existing context-bound inference move was compared against a fresh `SIMMING_BOT` decision at the same 3s decision allowance. All nine controls completed; median control wall time was 3.110s.

The treatment's `own score - exact-rack opponent best immediate reply score` proxy exceeded control in 2/9 states, versus the preregistered requirement of 6/9. Mean paired difference (treatment minus control) was -17.67 points. Per-state differences: `-30, -21, -84, +38, +2, -7, -35, -16, -6`. The directional action-value hypothesis failed on this cohort.

Decomposition of the same preregistered proxy: treatment own move score was lower in 7/9 states (mean treatment-control -20.0 points); treatment opponent best-reply score was higher in 3/9 states (mean treatment-control -2.33 points, so treatment replies were slightly lower on average). Thus the observed proxy deficit is mostly lower immediate scoring, with little average reply suppression. These are descriptive components, not independent gates.

This metric is a deliberately narrow one-ply tactical proxy: it omits leaves, future draws, score/tempo context, opponent uncertainty at decision time, and game outcome. Exact hidden racks were used only after both moves were selected. These opened states cannot establish general playing strength. The result does, however, show that better true-leave posterior scoring observed in some earlier states did not translate into this immediate defensive proxy. Do not promote or change defaults.

Retry1 repaired only treatment move extraction from frozen M548 stdout; the initial runner failed before any M552 evaluation calls. Retry1 freeze covers 39 inputs; hash mismatches: 0. Raw data: `M-552_true_rack_reply_value.json`; integrity: `M-552_integrity_audit_retry1.json`.

Next: diagnose whether this proxy disadvantage is driven by opening-board immediate reply exposure versus treatment's lower own score, using fresh history states and a preregistered state-level decomposition. Avoid tuning against these nine opened states.
