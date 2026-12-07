---
title: PowerShell literal-backslash-n JSON trailer seed-scan exception
audience: agent
agent_load: default
---

# 2026-12-06 M-409/M-410/M-411 literal `\\n` trailer (no matches)

## Route

- LOOP `NWL23-MACONDO-ELITE` / `PAIRED_ENGINE_PRESCREEN` / `DONE`
- next `PERFORMANCE_CYCLES_PAIRED_PRESCREEN_NO_PROMOTION`
- Engine cwd `mitsake/`. No champion/default change. No NASPA. No NWL23 cloud. No game arms. No seed invocation. No commit. No reset. No engine-file edits. Eight historical JSON files left unmodified.

## Scanner rule

`parse_experiment_json_text` in `benchmarks/benchmark.py`: after BOM-aware decode, `json.loads`. If that fails, `JSONDecoder.raw_decode` may return the object iff the remaining suffix is exactly the two characters backslash+n (`\\n`). Any other trailing text/whitespace outside the parsed value fails closed. Seed-bearing fields of the parsed object are still scanned. Zero-byte skip and UTF-16/UTF-32 BOM decode unchanged.

Audited files (object + literal `\\n` trailer): `M-409_analysis_manifest.json`, `M-409_implementation_freeze.json`, `M-409_implementation_freeze_amended.json`, `M-409_implementation_freeze_postfix.json`, `M-410_analysis_manifest.json`, `M-410_implementation_freeze.json` (freeze seeds **20267130–20267134**), `M-411_analysis_manifest.json`, `M-411_implementation_freeze.json` (freeze seeds **20266819–20266828**). Ledger rows for 20298311/20298315 unchanged.

## Tests

`mitsake/.venv` pytest `tests/test_root_benchmark_harness.py tests/test_paired_engine_benchmark.py -k "zero_byte or malformed_experiment_json or invalid_byte or utf16_bom or malformed_and_invalid or powershell_literal_newline or object_with_other_trailing"` → **11 passed**, exit 0.

## Validate-only (no arms)

Command: `python benchmarks/paired_engine_benchmark.py --baseline-bundle …/BENCH-root-harness-20298311-engine-snapshot.zip --candidate-bundle …/BENCH-last-board-context-candidate.zip --base-seed 20298315 --games 40 --validate-only`

Exit **0**, `"ok": true`, `"validate_only": true`. No further experiment JSON blocked the scan. Seed row **20298315 / 40** remains `RESERVED_NOT_INVOKED`. No arm subprocess.

Sidecar hashes: baseline zip `84e6662e94be9f9ced40c4e7df2c257cdeb31cb9afb8eb359aa50a320e48e2fc`, native `5a90e8154fea8f196fb13dd072cacb81a47369a1d3d98300e80492f9598703c3`; candidate zip (from JSON native) `2f69c6f4c0f3275c72e3285d82c495414993c0ff3b177d06348f8f394fc3e255`; candidate zip from prior sidecar `194d21f88f405dde2366c46423ff9d5b6029bb5780cbd871cc53b82519ed6433`. `native_bytes_differ` true; `non_native_files_identical` true.

Dirty tree left in place. `HEAD` `d4f07ba4`.
