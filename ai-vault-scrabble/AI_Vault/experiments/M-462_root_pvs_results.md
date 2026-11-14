# M462 results: root-level principal-variation search

## Data and correctness

M462 reused all 36 audited M458 development positions across 18 groups. Root mode 13 searched the first baseline-ordered action with the full window and later actions with one-point null windows, re-searching candidates that improved the incumbent. Every selected move was legal and exact utility matched mode 0 on every row.

## Results

- Wall-time geometric mean ratio: 0.7663.
- Node-count geometric mean ratio: 0.7355.
- Faster game groups: 15/18.
- Worst group wall ratio: 1.2992.
- Frozen development gate: passed.

This is a strong development signal, not independent confirmation or playing-strength evidence. The existing general search contains PVS logic, but the exhaustive exact solver did not use it at the root. M462 adds an opt-in exact-solver root mode and validates the null-window/re-search path on these positions.

## Decision

Advance root PVS to a fresh validation cohort. Preserve mode 0 as production default until fresh timing confirmation and a separate fair-budget playing-strength test establish practical benefit. Do not alter null-window/re-search rules based on M458 data.

Reproduction: `mitsake/.venv/Scripts/python.exe mitsake/scripts/m462_root_pvs_analysis.py --preflight`, then run the frozen analyzer.
