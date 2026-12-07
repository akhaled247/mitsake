---
title: Depth-two cap-hit fallback telemetry
audience: agent
agent_load: default
---

# 2026-12-06 depth-2 cap-hit fallback telemetry

## Route

- LOOP `NWL23-MACONDO-ELITE` / `BASELINE_FULL_TEST_GATE_REPAIR` / `ACTIVE`
- next `TRIAGE_AND_REPAIR_RECURRING_FULL_PYTEST_FAILURES_WITHOUT_WEAKENING_TESTS`
- Engine cwd `mitsake/`. No champion/default change. No NASPA. No NWL23 cloud transfer. No commit/reset/panel/network.

## Diagnosis

`test_rust_depth2_cap_hit_zero_ms` and the 0 ms arm of `test_cap_meter_timing_telemetry_preserves_frozen_decision` require `depth2_trials_fallback_depth1 == simulations` (planned 4). Native reported 0.

EX-017 / Python `_run_one_trial`: every scheduled trial is either a completed depth-2 (`depth2_trials_full`) or a depth-1 safety estimate (`depth2_trials_fallback_depth1`). Native `simulations` is `candidates * trials`.

Cause: uniform `equity_score_union` stops the trial schedule at the deadline (2026-11-28 overrun repair). At `cap_ms=0` that stop fires before any `evaluate_depth2_candidate_trial`, so neither full nor fallback increments. Choice already used equity-top because all visit counts stayed 0.

Not a frozen-move bug. Reporting 4 fallbacks without running depth-1 would falsify work.

## Repair

If the union deadline is already expired **before any trial**, run the scheduled trials through the existing depth-1 fallback path and invalidate selection (equity-top). Mid-search and between-round stops unchanged: no extra post-cap schedule, complete equal rounds still rank.

Stale comment at `chosen_reply` ply-0 refill: mode 0 does not draw there (ply 1 refills after opponent draw); modes 2–4 still draw after reply selection; mode 1 still reserves before comparing replies.

Files: `mitsake/scrabble_native/src/search.rs` only.

## Gate

Commands (cwd `mitsake/` unless noted):

- `.\.venv\Scripts\python.exe -m maturin develop --release` → release wheel
- `$env:SCRABBLE_NATIVE='1'; .\.venv\Scripts\python.exe -m pytest tests/test_rust_depth2_telemetry.py tests/test_rust_depth2_parity.py tests/test_rust_search_parity.py::test_search_matches_python_opening tests/test_depth2_rollout.py::test_m795_parallel_depth_cap_returns_legal_fallback_and_accounts_trials --tb=short` → **exit 0**; **10 passed in 0.60s**
- `mitsake/scrabble_native`: `cargo test --lib uniform_union_deadline --release` → **exit 0**; **2 passed**

No full suite, benchmark, commit, or reset.
