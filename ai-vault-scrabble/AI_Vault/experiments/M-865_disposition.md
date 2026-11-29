# M865 disposition: source feasibility failed

**Primary family:** Root candidate generation/action support. **Algorithm status:** untested. **Strength status:** no evidence.

The feasibility-only frame passed frozen source hashes and all four focused tests, then invoked all 264 preregistered local seeds. It produced 24 eligible roots but only three descriptor cells common to even/odd partitions, below the frozen 16-cell gate. The runner stopped at `FRAME_EXHAUSTED` after 582.832 seconds. It saved only seed/game/turn eligibility metadata and descriptor bins; it saved no root state or value.

This is a source-distribution/feasibility failure, not a QD algorithm failure. M740's one-seed infeasibility is now joined by a wider, different local seed frame showing low eligibility and narrow descriptor coverage. Do not extend the frame, relax registered eligibility, inspect hidden racks, calculate regret, or replay these labels. Retire feasibility seeds 8651001-8651264. The conditional source frame 8652001-8653200 was never invoked; mark it cancelled and do not use it under M865. M740/M819/M821/M830 cohorts remain excluded.

## Interpretation and next step

The blocker is the low-bag source distribution required by this specific exact-regret protocol. Continue MISSION research with a fresh three-family slate. A high-value follow-up could discover adversarial root positions through controlled legal-state synthesis or use a cheaper exact support-regret oracle, but it must not tune on M865's descriptor distribution or reuse its event rows. Keep the distinction between candidate-support diagnostics and general competitive strength.

Champion remains `champion-guarded-legacy-depth1`; M794 remains the latest valid competitive screen; no production defaults changed.

## Post-run correction

The original classification above as a source-distribution/feasibility failure is superseded by M-865_postrun_descriptor_bound_audit.md. The registered descriptor has at most nine attainable cells, so its 16-cell gate was impossible. M865's counts are retained, but the inference of low source coverage is withdrawn. Classify M865 as a protocol/design failure; QD and source coverage remain untested by this frame. Do not extend, replay, relax, or score it.
