---
title: Depth-two opening refill-order parity
audience: agent
agent_load: default
---

# 2026-12-06 depth-2 opening parity

## Route

- LOOP `NWL23-MACONDO-ELITE` / `BASELINE_FULL_TEST_GATE_REPAIR` / `ACTIVE`
- next `TRIAGE_AND_REPAIR_RECURRING_FULL_PYTEST_FAILURES_WITHOUT_WEAKENING_TESTS`
- Engine cwd `mitsake/`. No champion/default change. No NASPA. No NWL23 cloud transfer. No commit/reset/panel/network.

## Diagnosis

`test_depth2_search_matches_python_opening`: empty board, rack `ATESRIN`, seed 11, 4×3, 2500 ms, legacy max-score. Python chose `8H TEA` start `(7,7,'T')`; Rust chose `8F TEA` start `(7,5,'T')`.

Candidate ranking matched (four TEA placements, equity 10.7, score 6). Trial means did not (Python `[12.37, 13.33, 10.0, 12.1]` vs Rust `[8.13, 12.30, 10.27, 12.70]`). Tie keys, pool default `equity`, and legal movegen were not the cause.

Cause: default `counter_search_mode == 0` in `search.rs` `depth2_trial_value_with_terminal_mode` refilled the **root** rack from the bag **before** the opponent reply. Python `_depth2_trial_value` refills the opponent first, then the root (EX-017 C.5). Same shuffle count, different tile assignment and later RNG, so utilities and the argmax diverged.

## Repair

Removed the mode-0 early root refill. Ply 1 already refills the root after the opponent draw. Opt-in counter-search modes 1–4 unchanged. Added `test_legacy_depth2_opening_candidate_means_match_python` (same fixture; placement keys and candidate means). Existing parity assertions, seed, rack, budgets, and candidate count unchanged.

## Gate

Commands (cwd `mitsake/`):

- `.\.venv\Scripts\python.exe -m maturin develop --release` → built release wheel
- `.\.venv\Scripts\python.exe -m pytest tests/test_rust_depth2_parity.py tests/test_depth2_rollout.py::test_bagless_root_outplay_depth2_value_is_terminal tests/test_rust_search_parity.py::test_search_matches_python_opening --tb=short`

Result: **exit 0**; **6 passed in 0.40s**.
