# Session 207 — M-376 full-rack covariance signal

## Disposition

M-376 completed on the preregistered fresh cohort, seeds `20266639-20266678`, against M-357 `macondo-simming`: 40/40 games, balanced seats, zero truncations. M-310 passed all 40 games; 470/470 unseen-multiset checks passed and there were zero privacy violations.

The frozen analyzer selected 40 roots and completed 64 worlds/root with 12 candidates/root. The primary median root fraction of positively covarying pairs with paired variance below independent variance was 1.00; bootstrap 95% interval `[1.00,1.00]`. Median per-root mean paired/independent variance ratio was 0.513. This is return-variance mechanism evidence only; no strength, move quality, stopping calibration, or compute benefit was measured.

## Artifacts

- Preregistration: `experiments/M-376_bag_positive_return_covariance_preregistration.md` and `.json`.
- Results: `experiments/M-376_bag_positive_return_covariance_results.md` and `experiments/M-376_bag_positive_return_covariance.json`.
- Panel: `experiments/bench-external/M-376_paired_covariance_observation_20266639_40games.json`.
- Trace: `experiments/traces/M-376_paired_covariance_observation_20266639.jsonl` (949 rows).
- Correct M-310 audit: `experiments/M-310_live_data_audit_20266639_M376.json`.
- Wrong-id failed audit preserved: `experiments/M-310_live_data_audit_20266639_M376_wrong_id.json`. It used `M-376`; the recorded experiment id is `M-376-observation`. Corrected audit passed before candidate analysis.

## Process notes

An initial long analyzer invocation remained active when a retry was launched. The duplicate was stopped; one analyzer completed. The output records hashes of panel, trace, and corrected integrity input. No data or frozen thresholds were changed.

## Current state and continuation

The M-376 block is consumed. M-377 is now registered/frozen on seeds `20266679-20266718`; the next fresh seed after that block is `20266719`. The ladder remains blocked at rung 13, and EX-182, the champion, production defaults, and M-301 seal remain unchanged. No Git commit was made.

M-377 is preregistered with a frozen four-method comparison, 384 discovery evaluations/method/root, independent 256-world holdout, 30-root minimum, deterministic synthetic allocation/tie/deadline smoke, and fixed source hashes. Continue with the fresh panel, M-310, then the frozen analysis. Do not tune to M-376 returns.
