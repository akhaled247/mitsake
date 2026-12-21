# M1266 closeout: native transition fidelity

The frozen M1126 control game-1 cohort contained 40 public states from 40
source clusters. Six equity roots per state were evaluated under legacy and
`legal_state` transitions on 16 common discovery racks; transition-specific
choices were compared on 32 fresh common `legal_state` worlds. All planned
calls completed and all source hashes matched.

The transitions selected different roots in **15/40** states. Held-out
`legal_state` value for the legal-state-selected root exceeded the
legacy-selected root by **+0.178 points/decision**, with source-cluster
bootstrap 95% CI **[-1.004, +1.368]**. The preregistered interval and change
gates failed. The known refill-order approximation can change choices, but
this cohort does not show a consistent value loss from those changes.

Do not replace the legacy transition from this result. This is a native
depth-2 proxy comparison, not an authoritative game-outcome or strength test.

Preregistration: `M1266_native_transition_fidelity_screen_preregistration.md`.
Frozen views: `M1266_native_transition_fidelity_freeze.json`.
Result: `M1266_native_transition_fidelity_screen.json`.
Runner: `../../../mitsake/scripts/m1266_native_transition_fidelity_screen.py`.
No game outcomes, match seeds, or champion defaults were used.
