# M-380 screen results — telemetry survived; strength screen no-go

## Protocol and integrity

M-380 ran its preregistered five-pair screen on fresh seeds `20266769-20266773`. Both panels completed 5/5 with no truncation, the same seat for each paired seed, NWL23, and M-357 `macondo-simming` (`v0.13.8+NWL23.kwg+cgp-bot`). Total wall time was 1,271.759 seconds control and 2,296.578 seconds treatment, within the registered screen cap.

M-310 passed both arms with no exclusions or privacy violations: control 64/64 unseen-multiset checks; treatment 58/58. The merge now preserves `depth2_decision_budget_records` into every game row. The M-380 analyzer passed all eligible decision gates: 59 control and 57 treatment decisions had 12 unique roots, exactly 96 completed calls, no fallback/cap, and the frozen allocator visit schedules. Both cap-hit fractions were zero. There were no ineligible low-root records. The telemetry and fixed candidate-world-work comparison are valid.

This was not an equal elapsed-compute comparison. As a secondary diagnostic, mean search time per decision was 1,037.834 ms control versus 673.850 ms treatment (treatment 35.1% lower); mean root-generation time was 715.130 versus 628.273 ms. Recorded rollout time per eligible decision was 807.901 versus 685.409 ms. These are post-hoc runtime summaries, not a new gate and not a strength inference. They show the 96-call paired treatment used less CPU time while still performing worse on this screen. The appropriate conclusion is that the fixed-work treatment failed the registered continuation gate; its performance under matched elapsed compute remains unanswered.

## Screen outcome

| Seed | Control spread | Treatment spread | Paired delta | Search seat |
|---:|---:|---:|---:|---|
| 20266769 | +33 | −20 | −53 | A |
| 20266770 | +128 | +25 | −103 | B |
| 20266771 | −13 | −43 | −30 | A |
| 20266772 | −1 | −69 | −68 | B |
| 20266773 | +30 | −4 | −34 | A |
| **Mean** | **+35.4** | **−22.2** | **−57.6** | — |

Control W-L was 3-2; treatment W-L was 1-4. These are descriptive five-game screen outcomes, not a strength estimate. The frozen continuation rule required paired mean delta `> -40`; observed `-57.6` fails it. No confirmatory bootstrap was run and no confirmatory strength claim is made.

## Disposition and interpretation

Stop the fixed-root paired-sequential candidate at this registered screen. Retire conditional confirm seeds `20266774-20266793` unused; do not retry or replace any screen seeds. Next fresh seed is `20266794`.

This does not invalidate the telemetry pipeline or the exact equal-call comparison: both passed. It also does not establish general playing-strength harm from five pairs. It is a clear registered stop signal for this fixed-work candidate/configuration. The difference in exact-endgame solve counts (control 5, treatment 1) is descriptive and does not identify a causal mechanism. Any successor must be preregistered and use fresh seeds; do not tune move selection on this cohort. A compute-matched successor may use the independently audited runtime costs to preregister a larger paired treatment budget, but must validate elapsed-time parity on its fresh screen.

## Artifacts

- Frozen protocol, amendment, and source hashes: `M-380_fixed_root_telemetry_survival_preregistration.md` and `.json`.
- Control panel: `bench-external/M-380_screen_control_20266769_5games.json`.
- Treatment panel: `bench-external/M-380_screen_treatment_20266769_5games.json`.
- Turn traces: `traces/M-380_screen_control_20266769.jsonl`, `traces/M-380_screen_treatment_20266769.jsonl`.
- M-310 audits: `M-310_live_data_audit_20266769_M380_screen_control.json`, `M-310_live_data_audit_20266769_M380_screen_treatment.json`.
- Paired analysis: `M-380_screen_pair_analysis.json`.
- No confirmation panel or inferential strength estimate exists.
