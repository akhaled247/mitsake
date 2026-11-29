# Checkpoint: M781 stopped at first integrity failure (2026-11-20)

## Authority and champion

Current owner directive remains `docs/plan/mitsake-integration-efficiency-mission.md`. Champion remains `champion-guarded-legacy-depth1`; M752 remains opt-in. No production/default/promotion change.

## M781 disposition

M781 was preregistered/frozen as an eight-cluster, 8/16/32-trial M752 budget curve. Its 196-entry source freeze and seedless all-arm native/argv preflight passed. The collector process in session 15414 is terminal with exit code 1.

- Seeds 20297420-20297423: all three arms and initial-state pairing passed (four valid clusters).
- Seed 20297424: `budget32` arm hit its registered 900-second arm watchdog at 900.080s and created no panel; `budget8` and `budget16` arms passed, but the cluster failed integrity. Cluster elapsed 2394.259s.
- First-failure stop retired uninvoked seeds 20297425-20297427. Four valid clusters are below the registered minimum seven; **do not run the aggregator**. No M781 outcome values were inspected or aggregated. Do not reuse any M781 seed. Next fresh official seed is 20297428.

This establishes an operational infeasibility for the 32-trial arm on this cluster under its watchdog, not a strength/time result. Full disposition: `experiments/M-781_disposition.md`. Frozen preregistration, source freeze, reservation, logs, and partial data are preserved.

## Next action

Prepare a new, preregistered development comparison of 8 versus 16 trials only, using fresh seeds 20297428 onward, if it can still answer the owner mission's budget-selection question. Do not use M781's four valid clusters for selection or tune on its outcome artifacts. Preserve the same frozen paired strength/absolute-strength/time gates, worker configuration, instrumentation, no-retry policy, and independent-confirmation boundary; no 32-trial arm under the old 900-second limit. If a new protocol does not offer a defensible path to a package passing the gates, select the next concrete established-method integration from the ranked gap matrix. Keep the champion unchanged.

## Continuation commands/pointers

- Integrity progress: `experiments/M-781_collection_progress.jsonl` (terminal `STOP_FIRST_INTEGRITY_FAILURE`).
- The old `m781_aggregate.py` is ineligible: only four clusters passed the minimum-seven rule. Do not run it.
- Reconstruct actual arm integrity from `experiments/M-781_data/20297424/process_record.json`; do not inspect scores/spreads from M781 partial data.
- Current active registry route should be M782 preregistration, not M781 monitoring.
