# Session 215 checkpoint — M-380 screen no-go

## Verified result

- M-380 control and treatment each completed five games on identical fresh seeds `20266769-20266773`, no truncation. Total panel wall: 1,271.759 s control; 2,296.578 s treatment.
- Both M-310 audits passed with no exclusions/privacy violations: control 64/64 unseen checks; treatment 58/58.
- Telemetry survived end to end. M-380 analyzer validated 59 control and 57 treatment eligible depth-2 decisions: fixed 12-root scheme, exactly 96 completed calls, no fallback/cap. Cap-hit fractions were 0.0 in both arms. Paired seats matched.
- Per-seed treatment-minus-control spread deltas: `[-53, -103, -30, -68, -34]`; mean `-57.6`. The frozen continuation gate was `> -40`; it failed. No confirmatory bootstrap and no strength inference.
- Stop the candidate/configuration. Retire confirm seeds `20266774-20266793` unused, no retries. Next fresh seed: `20266794`.
- Do not tune on this five-pair cohort. No champion/default/EX-182 changes, no commit.

## Artifacts

- Result: `experiments/M-380_fixed_root_telemetry_survival_results.md`.
- Protocol and 21-item freeze: `experiments/M-380_fixed_root_telemetry_survival_preregistration.md` and `.json`.
- Control/treatment panels: `experiments/bench-external/M-380_screen_control_20266769_5games.json`, `.../M-380_screen_treatment_20266769_5games.json`.
- Traces: `experiments/traces/M-380_screen_control_20266769.jsonl`, `.../M-380_screen_treatment_20266769.jsonl`.
- M-310 audits: `experiments/M-310_live_data_audit_20266769_M380_screen_control.json`, `..._M380_screen_treatment.json`.
- Paired screen analysis: `experiments/M-380_screen_pair_analysis.json`.

## Next research cycle — M-381 diagnosis

Inspect the frozen sequential-halving scheduler and paired artifacts for several distinct explanations: estimator/selection bias under online policy feedback; strategic path divergence and endgame transitions; residual seed/opponent variance; and mismatch between offline holdout-regret and match-spread objectives. Do not treat post-hoc subgroups as confirmatory or adjust M-380 gates. Consult primary research on best-arm identification and risk-aware decision-making, translate alternatives into separate falsifiable candidates, and register one fresh diagnostic or strength screen before code/collection. No M-381 seeds are reserved; `20266794` is next only after registration.
