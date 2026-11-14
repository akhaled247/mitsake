# M-423 preregistration: return exact-endgame action before duplicate root generation

## Hypothesis

M-422 measured the bounded native exact solver at 5.749s while full `SearchAgent.choose()` took 7.797s on the same training position. Source inspection shows `choose()` regenerates every Python legal root play only to update root-generation counters, then returns the native exact solver's move. That duplicated diagnostic work is unnecessary: completed exact results and explicit legal fallback results already contain a valid move. Return immediately after accounting the exact result and skip root move generation on this branch.

This is a decision-path compute reduction, not a change to move utility. Exact solver/fallback selection, search budget, reserve, defaults, and promotion court remain unchanged.

## Protocol

- Baseline: frozen M-422 bounded solver and redundant post-solver root generation. Treatment: bypass that root generation only when exact endgame path produces a move.
- Correctness: completed move equals the bounded solver output; incomplete fallback remains legal; no move generation is skipped on non-exact paths. Focused existing Rust/Python exact tests and a targeted SearchAgent branch check.
- Timed evaluation: same three M420 M417 train/validation positions, three repetitions each; 5,750ms exact maximum, 6,000ms total configured budget, 250ms reserve, 6,250ms end-to-end ceiling. Stop at first ceiling violation. M417 test remains prohibited. Record solver time, full decision time, root generation count, exact/fallback flags, and exact continuation utility.

## Falsification and limits

Fail if any result is illegal, completion flags conflict, a completed exact action differs from the oracle, or any full decision exceeds 6,250ms. Passing establishes only a bounded compute-path mechanism on three reused diagnostics; it does not establish general strength or qualify for champion promotion. Do not tune reserve/ceiling or use a different cohort after inspecting results.

## Reproduction

Freeze source, runner, runtime, and hashes before timed replay. Build with the repository Rust workflow; run focused exact tests; run the frozen M423 script from `mitsake` with `.venv` and `PYTHONPATH=.`.
