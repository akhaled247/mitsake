# M-1039 closeout: cooperative deadline propagation

**Status: diagnostic gate failed; implementation remains uncommitted and opt-in.** Fresh local fixtures only; no Macondo, official seeds, default changes, or M-1038 invocation. The reserved M-1038 block **20301475 to 20301514** remains held.

Implemented absolute `Instant` propagation into parallel inner movegen workers. Worker interruption is returned to the parent; reply/response trials interrupted during generation return incomplete and are excluded from folds. Added deterministic Rust coverage for worker TLS cancellation, no-deadline serial/parallel best-play parity, and incomplete-trial rejection.

Release native build passed. Focused Rust tests passed (1 cancellation/fold test; 1 parity/worker test). Full pytest: **1936 passed, 10 skipped, 5 failed** in 1192.53 s. Failures: M-1011 and M-1013 telemetry/activation, dashboard task parsing, root benchmark seed-name guard, and serial BAI bridge. Baseline replay was not performed; therefore no full-gate pass or commit is claimed.

M-1039 early/mid/late results (control/treatment parity full-trial counts; action match; bounded control/treatment wall ms; treatment full trials/fallback/interrupted):

- **early:** parity 1280/1280, action match True; bounded 1208/1188 ms; treatment 484 full, 1 fallback, interrupted=True.
- **mid:** parity 960/960, action match True; bounded 1208/1189 ms; treatment 723 full, 1 fallback, interrupted=True.
- **late:** parity 1536/1536, action match True; bounded 1251/1189 ms; treatment 217 full, 1 fallback, interrupted=True.


Actions matched on all three fixtures. Treatment was interrupted on all three bounded cases and remained under the preregistered 1320 ms wall bound. The registered gate required exactly 768 `depth2_trials_full`; actual telemetry counts were 960 to 1536 because this counter aggregates trials across candidates while `simulations` was 768. This is a preregistration/measurement-unit mismatch, recorded as **GATES_FAILED** without changing criteria. No interrupted trial was folded in the deterministic cancellation test; bounded treatment fallback count was 1 each.

Artifact: `M-1039_profile.json`; runner: `mitsake/scripts/m1039_parallel_inner_movegen_deadline_diagnostic.py`; preregistration: `M-1039_parallel_inner_movegen_deadline_preregistration.md`. Next action: correct the metric definition prospectively in a new preregistration and use fresh fixture IDs for any follow-up. Keep M-1038 held.
