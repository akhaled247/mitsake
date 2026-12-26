# Reliability verification toolkit

Local deterministic procedures supporting
`.opencode/skills/deepseek-research-reliability/SKILL.md`.

## Scripts

- `reliability_gate.py`
  - `check-matrix <matrix.json> [--require-complete]` validates the
    requirements-to-test matrix fields and certification evidence.
  - `check-record <record.json>` validates evidence-backed claims, risk-tier
    requirements (tests discrimination, review, statistical validation),
    diff-audit hygiene, and stale/revision-mismatched evidence.
  - `audit-diff --repo <path> --base <git-ref> [--justification <file>]` is
    read-only and flags deleted test files, removed assertions/tests, added skip
    markers, and touched benchmark/reference-condition files. Exits nonzero if
    findings lack a justification file.
- `mutation_probe.py` applies exact find/replace mutations inside a detached
  temporary git worktree, runs a test command per mutant, restores the file, and
  reports detected/surviving mutants. It never edits the active checkout and
  refuses a dirty repository unless `--allow-dirty` is passed (still using HEAD).
- `score_reliability_benchmark.py --responses <dir>` scores response JSON files
  against `benchmark_cases.json` (defect detection, clean-case false positives,
  test discrimination, regression retention, verification evidence, optional
  allowance/time).

## Templates

- `requirements_matrix_template.json`
- `verification_record_template.json`
- `benchmark_cases.json`

## Current project tooling status (2026-12-26)

- Python: ~349 test files in `mitsake/tests`; pytest 9.1.1, sympy installed;
  hypothesis/z3/scipy/statsmodels/pandas not installed. Use sympy for symbolic
  checks now; propose installing Hypothesis/Z3 separately if justified.
- Rust: ~250 test markers in `mitsake/scrabble_native`; cargo/rustc installed;
  cargo-mutants/cargo-nextest absent. Use targeted isolated mutations via
  `mutation_probe.py`; propose cargo-mutants separately if broader coverage is
  justified.
- Go: `go` installed; `engine/` has no Go source yet, so Go fuzz/race/staticcheck
  infrastructure is deferred until Go code exists.
- Modulator is not installed/activated; see `MODULATOR_COMPATIBILITY.md`.

## Verification of the toolkit itself

Synthetic fixture tests were run before documenting completion: gate rejects
stale evidence/incomplete matrix/tier-2 gaps and accepts a valid record; diff
audit flags deleted test/unjustified change; mutation probe detects a caught
mutant and reports a surviving mutant on a disposable git repo; benchmark scorer
returns expected metrics on synthetic responses. See `SELF_TEST_EVIDENCE.md`.
