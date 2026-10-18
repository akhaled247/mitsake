# EX-092 — NWL23 S4 rung 1 (`macondo-hasty`) prefix

Status: **preregistered** before run.

## Hypothesis

Champion `SearchAgent` (rust, depth per EX-091 disposition, 6×4, legacy) yields a **classifiable** 10-game prefix vs `macondo-hasty` on NWL23 CGP. ENABLE EX-049 clears **do not transfer**.

## Protocol

- EX-043 CGP; Macondo v0.13.8; NWL23
- Harness: `scripts/s4_macondo_climb.py` → `ex043_macondo_panel.py`
- `search_rollout_depth` / cap from EX-091 (`ladder_search_depth`)

## Seeds

`20262281` … `20262290` (10 games).

## Gates

S4 `classify_prefix_panel` defaults (spec § Operational thresholds). No threshold edits after results.
