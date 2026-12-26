# Testing tooling assessment (Mitsake)

Inspected 2026-12-26 without installing dependencies or modifying engine files.

## Actual project surface

- Python engine package `scrabble-engine` with PyO3 Rust extension;
  `mitsake/tests` has ~349 `test_*.py` files; pytest 9.1.1 in
  `mitsake/.venv`; sympy and numpy installed; scipy, pandas, statsmodels,
  hypothesis, z3, sklearn, matplotlib absent.
- Rust crate `mitsake/scrabble_native` (Cargo edition 2021, pyo3 0.29) has ~250
  `#[test]`/`#[cfg(test)]` markers; `cargo`/`rustc` installed; cargo-mutants and
  cargo-nextest absent.
- `go` installed, but `engine/` currently contains no Go implementation; Go fuzz,
  race detector, go-mutesting, staticcheck are not applicable yet.
- Existing verification skills: `systematic-debugging`, `test-driven-development`,
  `verification-before-completion`, `requesting-code-review`, `peer-review`,
  `exploratory-data-analysis`, `statistical-analysis`, `rust-performance`,
  `search-diagnostics`, `engine-strength`, `match-experiment`.

## Candidate tool assessment

| Candidate | Status / relevance | Decision |
| --- | --- | --- |
| Hypothesis (Python property-based testing) | Not installed; directly fits invariants (tile conservation, legal transitions, scoring, probabilities) in pytest suite | **Recommend later approval** to add `hypothesis` to `requirements-dev.txt`/venv; until then use deterministic property loops in `reliability/`/tests helper. Do not install now (dependency change beyond authorized scope). |
| SymPy | Already installed; useful symbolic checks (probability normalization, expected values, small identities) | Use now for reproducible symbolic verification of math derivations. |
| Z3 solver | Not installed; useful for bounded invariant/constraint proofs, optional | Defer/recommend approval after a concrete proof target exists; deterministic exhaustive small-case checks first. |
| rapid (Rust PBT) | Not installed; dev-dependency change needed | Defer/recommend for Rust crate once property tests are prioritized; keep CI/runtime overhead small. |
| cargo-mutants | Not installed; strong targeted mutation testing for Rust | Recommend later approval; immediate fallback: `docs/research/reliability/mutation_probe.py` in isolated temp git worktree. |
| Go fuzz / race / go-mutesting / staticcheck | Tools available or installable, but `engine/` has no Go code yet | Defer until Go source exists; re-evaluate then. |
| External testing skills | Web search found community candidates (e.g. property-based testing guides); none verified as high-maintenance/provenance-clean enough to justify duplicate skill | No new external testing skills installed; use existing skills + local deterministic scripts. |

## Lightweight local alternatives implemented now

- `docs/research/reliability/reliability_gate.py` — requirements matrix,
  verification record/claim gates, diff audit for deleted/weakened tests.
- `docs/research/reliability/mutation_probe.py` — isolated temp git worktree
  mutation probe with detected/survived reporting.
- `docs/research/reliability/score_reliability_benchmark.py` + `benchmark_cases.json`
  — small local model-reliability benchmark scaffold/scorer.
- `docs/research/reliability/SELF_TEST_EVIDENCE.md` — actual self-test output.

No engine source, tests, dependencies, or benchmark conditions were changed.
