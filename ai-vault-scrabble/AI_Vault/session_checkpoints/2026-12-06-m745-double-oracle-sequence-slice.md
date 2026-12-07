---
title: M745 double-oracle sequence-form slice repair
audience: agent
agent_load: default
---

# 2026-12-06 M745 restricted double-oracle

## Route

- LOOP `NWL23-MACONDO-ELITE` / `BASELINE_FULL_TEST_GATE_REPAIR` / `ACTIVE`
- next `TRIAGE_AND_REPAIR_RECURRING_FULL_PYTEST_FAILURES_WITHOUT_WEAKENING_TESTS`
- Engine cwd `mitsake/`. No champion/default change. No NASPA. No NWL23 cloud transfer. No commit/reset/panel/network.

## Diagnosis

`test_m745_matches_full_sequence_form_and_has_legal_equilibrium[60]` compared `solve_restricted_double_oracle` value **-1** to independent `solve` **-3**, with reported exploitability 0.

Cause: restriction compiled a **pruned tree**. Off-path infosets disappeared even though they share a parent sequence. Embedded row plan violated full sequence-form equalities (case 60 residual **1.0** at P0 infoset `(0, (0, 2, (3, 3)))`: parent mass 1, children all 0). Full-game BR against that invalid embed returned -1, so the loop stopped early.

## Repair

Only `mitsake/scrabble_engine/m745_double_oracle.py`. Slice allowed sequences on the **full** compiled payoff/constraints (keep every infoset equality). Add BR sequences by full-game sequence id and close prefixes via `_actions_by_infoset` parents. Tests and expected values unchanged. M839/M842, seeds, and other sources untouched.

## Gate

Command (cwd `mitsake/`): `.\.venv\Scripts\python.exe -m pytest tests/test_m745_double_oracle.py --tb=short`

Result: **exit 0**; **5 passed in 1.39s**.
