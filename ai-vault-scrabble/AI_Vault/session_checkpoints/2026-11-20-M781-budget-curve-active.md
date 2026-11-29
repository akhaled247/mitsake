# Checkpoint: M781 frozen budget curve in progress (2026-11-20)

## Authority and champion

The active owner mission is `docs/plan/mitsake-integration-efficiency-mission.md`; the research-diversity policy's older QD/family route is superseded in this phase. Champion remains `champion-guarded-legacy-depth1`; M752 remains opt-in. No production defaults or promotion state changed.

## Preregistration and freeze

M781 preregisters a development-only M752 budget curve versus pinned Macondo v0.13.9 SIMMING, changing only uniform depth-2 trials per candidate: 8, 16, or 32. It uses eight fresh paired clusters, seeds 20297420-20297427, seat-swapped games, initial rack/bag integrity, 16 Mitsake and 16 Macondo workers, whole-tree/direct-helper CPU and full decision-wall telemetry. Resource bounds: 8 hours total, 900 seconds/arm, 2710 seconds/cluster. Minimum for selection is seven valid clusters; the registered selection gates and uncertainty rules are in `experiments/M-781_budget_curve_preregistration.md`.

Source freeze `experiments/M-781_source_freeze.json` covers 196 source/config entries and was created before its required seedless preflight. All three configurations (8/16/32) constructed successfully in `SearchAgent`; five M781 scripts passed `py_compile`; the seedless panel-command/native-loader preflight passed for all arms with zero game calls and `seed_consumed=false`. No full game or outcome was used in preflight.

## Live collection status

Collector command, from `mitsake/`:

```powershell
.\.venv\Scripts\python.exe .\scripts\m781_run_all.py --execute
```

It is running in unified exec session **15414**. Clusters 20297420-20297423 are `INTEGRITY_PASS` across all three arms, with initial-state pairing valid; elapsed cluster times were 1742.677, 720.302, 658.617, and 666.742 seconds. Seed 20297424 has been dispatched. Only integrity/progress metadata has been inspected; no outcome summaries have been opened or aggregated.

Do not edit frozen inputs, retry any cluster, peek at outcome files, or aggregate before the collector records completion/registered stop. Continue by polling session 15414 (or first verify process state if the handle is absent) and reading only `M-781_collection_progress.jsonl` for integrity progress. First failure retires remaining seeds; do not replace them. Aggregate exactly once only if collection stops/completes and at least seven clusters are integrity-valid.

## Artifacts and continuation

- Preregistration: `experiments/M-781_budget_curve_preregistration.md`
- Seed reservation: `experiments/M-781_seed_reservation.json`
- Source freeze: `experiments/M-781_source_freeze.json`
- Runner/collector/aggregator: `mitsake/scripts/m781_run_cluster.py`, `m781_run_all.py`, `m781_aggregate.py`
- Integrity-only progress: `experiments/M-781_collection_progress.jsonl`
- Data/logs: `experiments/M-781_data/`, `M-781_startup_logs/`

After collection, run `m781_aggregate.py` once only if the registered minimum is met, write a disposition and new continuation checkpoint, update task/experiment/hypothesis registries, and keep the champion unchanged. M780 aggregation is already closed and must not be rerun. M781 consumes 20297420-20297427; next fresh official seed after this block is 20297428.
