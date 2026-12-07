---
title: Zero-byte experiment JSON seed-scan skip
audience: agent
agent_load: default
---

# 2026-12-06 zero-byte JSON seed skip (no matches)

## Route

- LOOP `NWL23-MACONDO-ELITE` / `PAIRED_ENGINE_PRESCREEN` / `DONE`
- next `PERFORMANCE_CYCLES_PAIRED_PRESCREEN_NO_PROMOTION`
- Engine cwd `mitsake/`. No champion/default change. No NASPA. No NWL23 cloud. No game arms. No seed invocation. No commit. No reset. No engine-file edits.

## Scanner rule

`artifacts_already_use_seeds` in `benchmarks/benchmark.py`: skip `*.json` iff `len(raw)==0` (not valid JSON; no seeds). Nonempty: BOM UTF-32 then UTF-16 then UTF-8 / strict UTF-8, then `json.loads`. Fail closed on nonempty OSError/UnicodeDecodeError/JSONDecodeError.

Tracked empty capture preserved: `ai-vault-scrabble/AI_Vault/experiments/children/M-861/tier1_v02_runner.json` (0 bytes). Canonical M-861 is v03. No seeds recoverable.

## Tests

`mitsake/.venv` pytest `-k "zero_byte or malformed_experiment_json or invalid_byte or utf16_bom or malformed_and_invalid"` → **7 passed**, exit 0.

## Validate-only (no arms)

Command: `python benchmarks/paired_engine_benchmark.py --baseline-bundle …/BENCH-root-harness-20298311-engine-snapshot.zip --candidate-bundle …/BENCH-last-board-context-candidate.zip --base-seed 20298315 --games 40 --validate-only`

Exit 1 fail-closed: nonempty UTF-16 LE BOM non-JSON `experiments/M-208_fit_stdout.json` (2102 bytes). Seed row **20298315 / 40** remains `RESERVED_NOT_INVOKED`.

Sidecar hashes (preflight did not print JSON): baseline zip `84e6662e94be9f9ced40c4e7df2c257cdeb31cb9afb8eb359aa50a320e48e2fc`, native `5a90e8154fea8f196fb13dd072cacb81a47369a1d3d98300e80492f9598703c3`; candidate zip `194d21f88f405dde2366c46423ff9d5b6029bb5780cbd871cc53b82519ed6433`, native `2f69c6f4c0f3275c72e3285d82c495414993c0ff3b177d06348f8f394fc3e255`.

Dirty tree left in place.

## Follow-up 2026-12-06 — M-208 extension correction (no scanner/policy change)

`experiments/M-208_fit_stdout.json` was nonempty UTF-16 LE PowerShell traceback (2102 bytes), not JSON, and contained no seed IDs. Canonical stdout remains `experiments/M-208_fit_stdout.txt`. Bytes were left unmodified and `git mv`'d to `experiments/M-208_fit_stdout_error.txt` (SHA-256 `c24175dfe70e77c4035a3a6e603ef1369b2b3979235833206b144fce9acf8365`). Catalog row path/ext updated; role and ids unchanged. Seed ledger/status, engine, scanner policy, and results files were not edited. No matches, no arm subprocess. Re-ran exact paired `--validate-only` (seed 20298315, games 40): exit 1 fail-closed on nonempty malformed `experiments/M-409_analysis_manifest.json`; no arm subprocess. Seed row **20298315 / 40** remains `RESERVED_NOT_INVOKED`.
