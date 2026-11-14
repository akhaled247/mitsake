# Session 214 checkpoint — M-380 frozen and ready for screen

## Verified state

- M-379 remains a control-only telemetry evidence failure. M-310 passed its control cohort, but the merge omitted every per-decision budget record. Its treatment and confirm were withheld; seeds `20266745-20266748` and `20266749-20266768` remain retired.
- M-380 is preregistered and implementation-frozen. It adds the merge whitelist field, an unchanged-record regression, and an M-380-specific analyzer. The latter preserves M-379 gates while using M-380 panel IDs and registered bootstrap seed `3800001`; the M-379 analyzer remains unchanged.
- Synthetic full-schema panels produced through the actual `merge_external_scores` passed screen and confirm analysis. Eligible 12-root/96-call decisions and low-root records passed; cap/fallback eligible decisions were rejected.
- Quality: release wheel build passed; Rust library 74/74; `cargo fmt --check`; focused Python 20/20; full Python 571 passed, 1 skipped (427.40s). Full Python tests loaded the built wheel from `%TEMP%\mitsake-m380-wheel` to avoid stale global extension. No global Python changes.
- Frozen hashes, seeds, thresholds, and settings are recorded in `experiments/M-380_fixed_root_telemetry_survival_preregistration.json`. No M-380 outcomes collected. No champion/default/EX-182 changes.

## Next — fresh M-380 screen

From `mitsake/`, use the isolated wheel runtime and panel runner:

```powershell
$env:PYTHONPATH = Join-Path $env:TEMP 'mitsake-m380-wheel'
$env:SCRABBLE_ENGINE = 'rust'
$env:PYTHONUNBUFFERED = '1'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM = '1200'
```

Common panel args:

```text
--base-seed 20266769 --games 5 --macondo-opponent macondo-simming --include-search-rack-in-turns --overwrite --search-trials 8 --search-candidates 12 --search-rollout-depth 2 --search-rollout-depth-ms-cap 6000 --search-exact-endgame-tile-threshold 6 --search-opponent-rack-model uniform --search-candidate-pool equity_score_union --search-depth2-objective spread --search-depth2-transition legacy --search-depth2-rack-sampling uniform --search-rollout-utility legacy
```

Control first:

```powershell
python scripts/ex043_macondo_panel.py <common args> --experiment-id M-380-screen-control --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\M-380_screen_control_20266769_5games.json --turn-jsonl-out ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-380_screen_control_20266769.jsonl --search-depth2-allocator uniform_fixed12
python scripts/m310_live_data_audit.py --panel-json ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\M-380_screen_control_20266769_5games.json --turn-jsonl ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-380_screen_control_20266769.jsonl --experiment-id M-380-screen-control --output-json ..\ai-vault-scrabble\AI_Vault\experiments\M-310_live_data_audit_20266769_M380_screen_control.json
```

Before treatment, confirm control M-310 passes, there are five complete games, and every game row retains `depth2_decision_budget_records`; check each record’s root IDs/visits/calls against the frozen analyzer. If this evidence gate fails, stop and retire the remaining screen block without treatment.

Then run treatment on the same base seed and common args with ID `M-380-screen-treatment`, output `M-380_screen_treatment_20266769_5games.json`, trace `M-380_screen_treatment_20266769.jsonl`, and allocator `paired_sequential_halving`; run its M-310 audit to `M-310_live_data_audit_20266769_M380_screen_treatment.json`.

Analyze only after both audits pass:

```powershell
python scripts/m380_fixed_root_pair_analysis.py --phase screen --control ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\M-380_screen_control_20266769_5games.json --treatment ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\M-380_screen_treatment_20266769_5games.json --control-integrity ..\ai-vault-scrabble\AI_Vault\experiments\M-310_live_data_audit_20266769_M380_screen_control.json --treatment-integrity ..\ai-vault-scrabble\AI_Vault\experiments\M-310_live_data_audit_20266769_M380_screen_treatment.json --output ..\ai-vault-scrabble\AI_Vault\experiments\M-380_screen_pair_analysis.json
```

Use exact screen seeds `20266769-20266773` across both arms; do not replace/retry. Conditional confirm seeds are `20266774-20266793` only if all registered screen, telemetry, M-310, cap, and spread gates pass. Next fresh seed is `20266794`.

## Source pointers

- M-380 preregistration, amendment, freeze hashes: `experiments/M-380_fixed_root_telemetry_survival_preregistration.md` and `.json`.
- M-379 no-go record: `experiments/M-379_fixed_root_equal_budget_results.md`.
- Merge implementation/test: `mitsake/scripts/run_bench_external.py`, `mitsake/tests/test_bench_external.py`.
- Analyzer/test: `mitsake/scripts/m380_fixed_root_pair_analysis.py`, `mitsake/tests/test_m380_fixed_root_telemetry.py`.
