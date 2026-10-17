# Session 39 — EX-041 adopt guarded search

- **Git:** `4ee5c1e`, dirty
- **LOOP:** `iteration=2|gate=PASS|open_tasks=EX-037-optional`

## Research

- `docs/plan/search-effectiveness-research.md` (Quackle/Macondo MC, EX-034 mechanism).
- Post-mortem: low trial count + harmful score-sacrifice overrides.

## Implementation

- `reject_score_sacrifice_override` on `SearchAgent` + `match_eval` (default **on**, D-041).
- Tests: `tests/test_search_score_sacrifice_guard.py`.

## Evidence

- P0 40-game guard vs heuristic: mean **+4.0** (`EX-041_guard_vs_heuristic_20261601_40games.json`).
- Paired vs legacy champion same seeds: **+53.25**, CI **+13.61 to +92.89**.
- Legacy champion mean was **−49.25** on same panel.
- `pytest`: **250 passed**, 2 skipped.

## Artifacts

- `AI_Vault/experiments/EX-041_score_sacrifice_guard_results.md`
- `CHAMPION_REGISTRY.md` → `champion-guarded-legacy-depth1`
