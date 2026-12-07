---
title: UTF-16 BOM experiment JSON seed scanner
audience: agent
agent_load: default
---

# 2026-12-06 UTF-16 BOM seed JSON scan (no matches)

## Route

- LOOP `NWL23-MACONDO-ELITE` / `PAIRED_ENGINE_PRESCREEN` / `DONE`
- next `PERFORMANCE_CYCLES_PAIRED_PRESCREEN_NO_PROMOTION`
- Engine cwd `mitsake/`. No champion/default change. No NASPA. No NWL23 cloud. No matches. No seed reservation. No commit.

## Delivered

`decode_experiment_json_bytes` in `benchmarks/benchmark.py` reads experiment JSON bytes, detects UTF-32 then UTF-16 then UTF-8 BOM, else strict UTF-8, then `json.loads`. Fail-closed on OSError / UnicodeDecodeError / JSONDecodeError. Ledger status unchanged.

Live file `ai-vault-scrabble/AI_Vault/experiments/children/M-860/tier1_runner.json` starts `ff fe` (UTF-16 LE BOM) and now parses (`experiment_id` M-860).

## Tests (focused only)

`mitsake/.venv` `python -m pytest` on five scanner tests → **5 passed** (exit 0). No panels, arms, or seed ledger edits.

Dirty tree left in place.
