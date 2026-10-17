# Session 43 — EX-044 runtime STOP (S2)

**Date:** 2026-10-17  
**git:** `4ee5c1e54821204ae6d306fb7bbf45caa061940d` (dirty tree)  
**Initiative:** S2-strength

## Done

- S2-1: spec approved (`D-S2-1`); open questions defaulted in spec.
- S2-2: `EX-044_simulation_budget_preregistration.md`, seeds `20261721+`, registry row, `ex044_simulation_budget.py` + tests.
- S2-3: runtime probe → **STOP_AT_RUNTIME_GATE** (`D-044`). Artifact `EX-044_simulation_budget_probe_20261721_4games.json`, results md.

## Skipped (per prereg / defaults)

- S2-4, S2-5: prefix/main (runtime STOP).
- S2-7: EX-046 OSS (no SC-INT continue; owner OSS-only bet **no**).
- S2-8: EX-045 lane 2 (sequential default; EX-044 STOP satisfies lane-2 prerequisite only if owner starts new prereg — not auto-run).

## Gates

- `python -m pytest --tb=line --override-ini addopts= -q` → **261 passed**, 2 skipped.

## Packets

`DONE|S2-strength|status=HALTED|reason=ex044_runtime_gate|rev=4ee5c1e|pytest=261pass|artifact=EX-044_simulation_budget_probe_20261721_4games.json|conservative_s=5605.9`

## Owner report (canonical example)

Human closing block for loop exits: `tasks/loop-exit-report-template.md` § Example EX-044 S2 halt.
