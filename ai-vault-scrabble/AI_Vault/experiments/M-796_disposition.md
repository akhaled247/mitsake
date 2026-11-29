# M796 disposition: fresh six-ply screen stopped after Modern Standby

**Status:** operational integrity stop; no strength result, no confirmation, and no promotion. M796 is closed under its registered first-failure rule.

## Collection outcome

- Seed 20297477: both arms passed integrity; this is one valid cluster, below the registered minimum of seven.
- Seed 20297478: adaptive arm passed integrity, then the control arm timed out without a complete panel. Pairing is invalid and the cluster failed integrity.
- Seeds 20297479-20297484 were not invoked. The first-failure rule retires the entire reserved block 20297477-20297484; next fresh official seed is 20297485.
- No game outcomes were examined, no aggregate was run or created, and no strength estimate is available.
- The reversible execution-state request was accepted and restored; AC was online. This indicates the guard worked as registered, but does not override explicit lid or power-button actions.

## Failure diagnosis

Windows System events show Modern Standby entered at 16:33:46 local on 2026-11-21 following a Power Button event, re-entered at 16:33:48, and exited at 20:18:09 following another Power Button event. The interrupted control arm's recorded wall duration was 12,908.97 seconds despite a 900-second arm watchdog; only five of the expected Macondo helper calls completed. This is consistent with suspension during Modern Standby and elapsed `QueryPerformanceCounter` time being included after resume. M795 independently exhibited the same class of failure after a lid event; see `M-795_watchdog_diagnosis.md`.

The request/release guard did not fail: it cannot and must not defeat an explicit user power-button or lid policy. The frozen wall-clock limit therefore correctly invalidated the arm. This is an environment/resource failure, not a falsification of the six-ply strategic hypothesis and not evidence of a search hang. Preserve the incomplete artifacts without inspecting their game outcomes.

## Interpretation and continuation

M796 does not select the six-ply arm. M795 and M796 both lack valid comparative strength results. Do not retry, aggregate, or reuse any M796 seed. Do not launch another competitive screen on this machine until the owner-selected execution environment can avoid explicit suspend events for the full collection, or a different continuously available host is used. Continue independent source and algorithm research while this constraint is unresolved. Champion and production defaults remain unchanged.

Artifacts: `M-796_seed_reservation.json`, `M-796_collection_progress.jsonl`, `M-796_startup_logs/power_guard.json`, and raw integrity artifacts under `M-796_data/`. Exact runner: `mitsake/.venv/Scripts/python.exe mitsake/scripts/m796_run_all.py --execute` (do not rerun against the retired block).
