# M805 disposition: full bagless proof search is impractical at six seconds

**Status:** correctness passed; registered exact-completion feasibility gate failed. No strength inference or promotion.

## Integrity and frozen result

The M804 rack-order assertion was corrected in a new runner and preregistered before using fresh local seeds 8040101-8040116. Capture reached the fixed target of eight legal bag-empty positions: four with 7-10 combined rack tiles and four with 11-14. All eight paired default/bounded calls returned. Public reconstruction, legal application, and tile invariants passed. A zero-budget extended call returned an incomplete legal fallback and preserved tile invariants. All treatment calls returned within the 7,200 ms watchdog.

The native bounded exact solver completed **1/8** positions. Seven searches hit the 6,000 ms budget without proving a complete root result. The sole completion had eight total rack tiles and finished in 849 ms; incomplete searches consumed 5.7-6.0 seconds of process CPU. The preregistered gate required at least 4/8 completions, so the package failed. No Macondo, official seed, or competitive panel was used.

## Interpretation

The limitation is computational rather than informational: at bag zero, tile conservation reconstructs the opponent rack correctly, but full terminal proof search is usually too expensive in this 7-14 total-rack cohort. Do not raise the time cap, narrow the cohort based on these outcomes, or reuse these states. Close M805's full exact-search package for the registered 6-second regime.

The next distinct mechanism is anytime horizon search: evaluate a fixed root set at a common shallow depth with greedy terminal completion, then deepen a screened subset while preserving the last complete root choice. This follows Macondo's documented endgame-horizon/greedy-leaf pattern and tests a different contract from all-or-nothing proof search.

## Artifacts and reproduction

- Preregistration: `M-805_bagless_endgame_extension_preregistration.md`
- Runner: `mitsake/scripts/m805_bagless_endgame_extension.py`
- Freeze, positions, progress, and results: `M-805_bagless_endgame_extension_{freeze,positions,progress,results}.json*`
- Run from `mitsake/`: `.venv/Scripts/python.exe scripts/m805_bagless_endgame_extension.py`
- Focused existing native exact parity test: `bounded_exact_completion_matches_uncapped_solver` passed.

Local seeds 8040101-8040116 are consumed/retired. M804's earlier capture seeds 8040001-8040016 also remain retired because its correctness stop occurred after position capture. No official seed was reserved; champion and defaults unchanged.
