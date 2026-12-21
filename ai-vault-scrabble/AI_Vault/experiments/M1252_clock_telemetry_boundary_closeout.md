# M1252 charged-clock telemetry boundary closeout

Date: 2026-12-21

## Change

When a match emits turn telemetry, per-agent game-summary decision times now come from the same completed-turn events as the archived `decision_elapsed_ms` values. Matches without a turn observer retain the existing local `choose` wrapper. This removes a boundary mismatch: `play_match` times public-view argument construction, while the previous summary wrapper began after that construction.

The regression test injects 1 ms of public-view construction time and asserts that both agents' summary arrays equal the charged turn-event arrays exactly.

## Validation

- Focused surface: `tests/test_macondo_decision_wall.py`, `tests/test_macondo_bestplay_wall.py`, and `tests/test_m1247_view_generation_audit.py`: **14 passed**.
- Candidate full suite: `python -m pytest --tb=line --override-ini addopts= -q`: **2,026 passed, 11 skipped, 7 failed** (1,376.53 s).
- Exact pre-fix full-suite replay, same command: **2,025 passed, 11 skipped, 7 failed** (1,671.69 s). Failure-node sets are identical:
  - `test_ex043_native_partial_flag_requires_pair_trial_samples`
  - `test_m1011_validate_only_passes`
  - `test_m1013_mechanism_activation_on_first_fixture`
  - `test_m1026_move_stability_court_on_first_fixture`
  - `test_ex043_cli_unknown_opponent`
  - `test_seed_registry_file_is_strict_utf8`
  - `test_lifecycle_section_does_not_name_next_fresh_seed`

The pre-existing full-suite failures are preserved. The candidate adds one passing regression test and no new failing nodes. No tests were skipped or suppressed to obtain this result.

## Scope

This is measurement-integrity infrastructure only. It does not change search choices or establish a playing-strength gain. M1251 remains closed at its original integrity stop; this fix was made afterward and cannot rehabilitate M1251. Any further experiment must use this shared clock source and fresh preregistration/seeds.

Baseline full-suite log: `M1252_telemetry_baseline_pytest.log`.
