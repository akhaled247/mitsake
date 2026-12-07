---
title: M795 serial-parallel fixed-world draw order
audience: agent
agent_load: default
---

# 2026-12-06 M795 serial vs parallel draw scheduling

## Route

- LOOP `NWL23-MACONDO-ELITE` / `BASELINE_FULL_TEST_GATE_REPAIR` / `ACTIVE`
- next `TRIAGE_AND_REPAIR_RECURRING_FULL_PYTEST_FAILURES_WITHOUT_WEAKENING_TESTS`
- Engine cwd `mitsake/`. No champion/default change. No NASPA. No NWL23 cloud transfer. No commit/reset/panel/full suite.

## Diagnosis

`test_m795_parallel_fixed_world_value_matches_serial` (depth 2/4/6 × bag_count 2–7) asserted `parallel == serial` at L486. Example: parallel 4.3 vs serial 3.8.

Not numerical aggregation. Same residual `draw_order` was consumed in different ply order.

- Serial `depth2_trial_value` mode 0 (2026-12-06 opening refill parity): no pre-reply root refill; opponent refill then ply-1 root refill (Python `_depth2_trial_value` / EX-017 C.5).
- Parallel `parallel_legacy_trial_value` still drew the root refill from `draw_order` before the opponent reply, so later opponent draws and the root counter rack diverged.

Related to the refill-parity patch; that change was serial-only. RNG/Python shuffle is not in this diagnostic (fixed world). Worker count is not a parameter; bag_count 2–7 was the second axis.

## Repair

Removed the early root refill in `parallel_legacy_trial_value`. Ply-1 residual draw already refills the root. Test-only helpers `refill_rack_from_world` / `add_tokens_to_rack` are `#[cfg(test)]`.

Files: `mitsake/scrabble_native/src/search.rs` only.

## Gate

cwd `mitsake/`:

- `.\.venv\Scripts\python.exe -m maturin develop --release` → release wheel
- `.\.venv\Scripts\python.exe -m pytest tests/test_depth2_rollout.py::test_m795_parallel_fixed_world_value_matches_serial --tb=short` → **exit 0**; **18 passed in 0.44s**
- `.\.venv\Scripts\python.exe -m pytest tests/test_depth2_rollout.py::test_m795_serial_interruption_rolls_back_rng tests/test_depth2_rollout.py::test_m795_parallel_depth_cap_returns_legal_fallback_and_accounts_trials --tb=short` → **exit 0**; **4 passed in 0.30s**

No full suite, benchmark, commit, or reset. Dirty tree otherwise preserved.
